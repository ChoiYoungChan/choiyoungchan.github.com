---
layout: single
lang: ja
locale: ja-JP
title: "Transactional Outbox：DBコミットとイベント発行の不整合を防ぐ"
excerpt: "Outboxの原子的保存、Relayの再処理、at-least-once配信と冪等な消費者を解説します。"
description: "Outboxの原子的保存、Relayの再処理、at-least-once配信と冪等な消費者を解説します。"
permalink: /ja/design-pattern/transactional-outbox-reliable-events/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:45:00 +0900
---

## 注文を保存したのにイベントが発行されなかった場合

注文サービスが注文をDBに保存してOrderCreatedをメッセージブローカーへ送信するとします。独立した操作には障害が発生する隙間があります。

- DBコミット成功・発行失敗：注文は存在しても後続処理が始まらない。
- 発行成功・DBコミット失敗：存在しない注文を他サービスが処理する可能性がある。

Transactional Outboxは業務データと発行すべきイベントを同じDBトランザクションで保存するパターンです。外部ブローカーへの送信は別のRelayが担当します。

## 1. データモデルと原子的な保存

```sql
CREATE TABLE orders (
    id TEXT PRIMARY KEY,
    amount INTEGER NOT NULL
);

CREATE TABLE outbox (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    payload TEXT NOT NULL,
    published_at TIMESTAMP NULL
);
```

同一トランザクションで両方のレコードを作成します。

```sql
BEGIN;

INSERT INTO orders(id, amount) VALUES ('o-001', 25000);
INSERT INTO outbox(event_id, event_type, aggregate_id, payload)
VALUES ('e-001', 'OrderCreated', 'o-001', '{"amount":25000}');

COMMIT;
```

本番ではパラメータバインディングを使用し、同じ業務要求を再試行しても注文が増えないよう、一意キーの方針を定義します。

## 2. Relayの障害シナリオ

Publisherは未発行の行を読み、ブローカーに送信し、成功応答を受けた後にpublished_atを更新します。

ブローカーが受理した後、状態更新前に停止する可能性があります。次の実行では同じevent_idが再発行されることがあります。Outboxだけでexactly-once処理まで自動的に保証されるわけではありません。

複数Relayを実行する際は行ロックやclaim/leaseなどDBに適した処理の占有方法を使います。PostgreSQLはSELECT FOR UPDATE SKIP LOCKEDに対応します。長いネットワーク呼び出しの間に大きなトランザクションを保持せず、leaseを用いる場合は有効期限と再処理規則が必要です。

## 3. 消費者による重複処理の防止

消費者は処理済みevent_idを一意キーとして保存できます。

```sql
CREATE TABLE processed_events (
    event_id TEXT PRIMARY KEY
);
```

PostgreSQLの場合、INSERT INTO processed_events ... ON CONFLICT DO NOTHING RETURNING event_idでイベントが新規か判定します。挿入できた場合のみ同じトランザクションで業務状態を更新します。更新が失敗すれば処理済み記録もロールバックし、再試行できます。

外部決済・メールなど同じDBトランザクションに含められない副作用には受信側の冪等キーや永続的な状態機械を用います。

## 4. 検証シナリオ

| 障害場所 | 期待結果 |
|---|---|
| 注文挿入直後の例外 | 注文もOutboxも存在しない |
| コミット直後にRelay停止 | Outboxが残り再起動後に処理 |
| ブローカー受理後の更新失敗 | 同一event_idを再試行可能 |
| 消費者の業務更新失敗 | 記録と業務状態を一緒にロールバック |

障害点ごとに例外を注入してレコード数とイベントIDを検証します。再試行回数、最古の未発行イベントの経過時間、消費遅延、重複配信率を記録します。保存期間と削除方針も定義します。

## 5. 採用する場面

別サービスやメッセージブローカーへ業務変更を届ける必要があり、欠落が問題となる場合に有効です。一つのDB内のCRUDのみなら通常のトランザクションで十分なこともあります。集約単位の順序が重要ならシーケンスやブローカーパーティションの方針も追加します。

### 運用チェックリスト

未発行行の検索に適したインデックスを設計し、複数Relayで再試行を検証します。重複イベントが金額や在庫の変更を二度発生させないことを確認します。ブローカーの受理と消費者の処理完了は別の指標にしてください。

## 参考資料

- [AWS Prescriptive Guidance: Transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
- [PostgreSQL SELECT and SKIP LOCKED](https://www.postgresql.org/docs/current/sql-select.html)
