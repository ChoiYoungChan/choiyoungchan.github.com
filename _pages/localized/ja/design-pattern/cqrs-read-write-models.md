---
layout: single
lang: ja
locale: ja-JP
title: "CQRS：読み取りモデルと書き込みモデルを分ける理由とコスト"
excerpt: "CommandとQueryの契約、Projection、結果整合性、単純CRUDとの選択基準を解説します。"
description: "CommandとQueryの契約、Projection、結果整合性、単純CRUDとの選択基準を解説します。"
permalink: /ja/design-pattern/cqrs-read-write-models/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:22:32 +0900
last_modified_at: 2027-01-01 22:45:00 +0900
---

## データの参照と変更の責務は異なる

注文データを保存するには重複注文や在庫制約を確認する必要があります。一方で営業ダッシュボードは日別注文合計や取引先ごとの状態を素早く表示することが重要です。それぞれに適したデータ構造は異なることがあります。

CQRSは状態を変更するCommandと状態を参照するQueryの論理モデルを分ける方法です。二つのDBやEvent Sourcingが必須というわけではありません。

## 1. 一つのDBでもモデルを分離できる

```text
Command API -> 업무 규칙/검증 -> orders 테이블
Query API   -> 조회 전용 모델 -> orders 및 집계 데이터
```

Pythonでインターフェースの形を示します。

```python
class OrderCommands:
    def __init__(self, store):
        self.store = store

    def place(self, order_id: str, amount: int):
        if amount <= 0:
            raise ValueError("positive amount required")
        self.store.insert_order(order_id, amount)

class OrderQueries:
    def __init__(self, read_model):
        self.read_model = read_model

    def daily_summary(self, day: str):
        return self.read_model.find_daily_summary(day)
```

Commandは業務状態を変更し、Queryは状態を読みます。本番ではDBの一意制約とトランザクションによって識別子の重複や在庫・状態の不変条件を保ちます。読み取りモデルの利便性が書き込みポリシーを決めないようにします。

## 2. Projectionと結果整合性

大規模な検索が業務テーブルの書き込み性能を低下させるなら、読み取り向けのProjectionを別に維持する方法があります。例えば注文状態変更イベントで日別集計を更新します。

```text
orders transaction -> durable event/outbox
                     -> projection updater
                     -> daily_summary read model
```

注文直後には画面へまだ反映されない場合があります。Read-your-writesが必要なら authoritativeな書き込みモデルを直接読む、あるいはProjectionの反映完了を確認するという別設計が必要です。

## 3. 重複と再処理

Projectionのハンドラーは同じイベントを二度受け取っても集計を二重計上してはいけません。イベントIDの処理記録と原子的な更新、または正本から再構築できる設計を用います。

ネットワーク分断、遅延到着、順序逆転、スキーマ変更の対応には運用負荷が増えます。DBを増やす前にインデックス、必要列のみの取得、集計クエリのコストを確認します。

## 4. 選択基準

| 単純なCRUDが適する場合 | CQRSが有効な場合 |
|---|---|
| 小規模サービス | 読み書きの負荷や形が大きく異なる |
| 一つのモデルで十分 | 複数の非正規化ビューが必要 |
| 即時の整合性を重視 | 一部の参照は遅延を許容 |

Command処理量、検索遅延、Projection lag、再処理結果、障害復旧時間を計測します。コスト低減や開発上の明快さにつながったか検証しましょう。

### 運用例

ダッシュボードで最新受理イベントと最新反映イベントのシーケンス差を測り、データの更新時刻を表示します。再構築したProjectionの合計が注文の正本と一致することを確かめます。決済・在庫のように即時の正しさが必要な箇所では正本を参照します。

## 参考資料

- [Martin Fowler: CQRS](https://martinfowler.com/bliki/CQRS.html)
- [Azure Architecture Center: CQRS](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs)
