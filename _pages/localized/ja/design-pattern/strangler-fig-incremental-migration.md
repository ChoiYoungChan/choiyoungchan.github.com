---
layout: single
lang: ja
locale: ja-JP
title: "Strangler Figパターン：既存サービスを維持しながら段階的に置き換える"
excerpt: "既存アプリの段階移行に必要なルーティング、データ所有権、検証、ロールバックと廃止を解説します。"
description: "既存アプリの段階移行に必要なルーティング、データ所有権、検証、ロールバックと廃止を解説します。"
permalink: /ja/design-pattern/strangler-fig-incremental-migration/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:48:17 +0900
last_modified_at: 2027-01-01 22:46:00 +0900
---

## 古いシステムを一度に置き換えるべきか

長年運用されたサービスのコード構造を改善しつつ、既存機能の提供を続ける必要があるとします。システム全体を一度に交換すると、アプリ、DB、認証、外部連携の互換性問題がいつ現れるか予測しにくくなります。Strangler Figは機能境界を定義し、小さな範囲から新しいコンポーネントへ移行する方法です。

新しいシステムを延々と追加するのではなく、既存の責務を減らし、不要になった経路を検証後に廃止することが目標です。

## 1. ルーティングで小さな範囲から交換

```text
利用者 -> Router
          ├─ /legacy/... -> 旧サービス
          └─ /reports/... -> 新レポートサービス
```

最初の対象は依存が少なく、読み取り専用などデータ変更リスクが低い機能を選べます。公開URLを維持し、Router内部で実装を切り替えます。

ルーティングの疑似コード：

```python
def route(request, flags):
    if request.method == "GET" and request.path.startswith("/reports/"):
        if flags["new_reports"]:
            return new_report_service(request)
    return legacy_service(request)
```

本番では経路の正規化、認証、認可、内部ネットワーク制限とエラー応答の一致を確認します。Feature flagは変更範囲を制御するもので、認可を代替するものではありません。

## 2. データの所有権を決める

新しい参照サービスが同じ正本DBを読むか、レプリカを利用するか決めます。二つのサービスが同じ業務状態を独立に変更すると不整合が生じる恐れがあります。

書き込み移行では正本へ書き込むサービスを明確にし、移行期間のイベント連携とスキーマ互換性を設計します。Dual writeは部分失敗や再試行で不整合を起こしやすいため、可能なら書き込み経路を一つに保ちます。

## 3. 検証とロールバック

| 段階 | 確認事項 |
|---|---|
| 移行前 | 旧実装の代表的な要求・応答 |
| 比較 | 同じ入力への応答の主要項目 |
| 切り替え | 限定機能または利用者に新経路を適用 |
| 観察 | エラー率、遅延、不整合、問い合わせ |
| 廃止 | 旧経路が不要になったことを確認 |

Shadow trafficで新しい参照実装を比較できます。決済や送信など副作用のある要求を両方で実行してはいけません。書き込みは別のテストデータや副作用のない比較モードを使います。

切り替え後にデータ変更が発生した場合、flagを戻すだけではロールバックが完了しないこともあります。旧実装が新しいデータ形式を読めるか検証します。

## 4. 適さない場合

機能が少なく互換性検証が簡単なアプリなら一度の交換が経済的なこともあります。境界を細分化し過ぎるとルーター、ネットワーク、運用負荷が増えます。段階移行の終了条件と各モジュールの責務を明確にしてください。

### リリースチェックリスト

応答コード、応答内容、権限動作の契約テストを作成します。機能または対象利用者ごとに公開し、遅延とエラー率を基準値と比較します。移行後に書き込んだ代表データでもロールバックできることを確認し、有効なトラフィックが残っていない場合のみ旧経路を廃止します。

## 参考資料

- [Martin Fowler: Strangler Fig Application](https://martinfowler.com/bliki/StranglerFigApplication.html)
- [Azure Architecture Center: Strangler Fig pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig)
