---
layout: single
lang: ja
locale: ja-JP
title: "Python構造化ログとCorrelation ID：並行要求のエラーを追跡する"
excerpt: "標準loggingとcontextvarsを使った要求単位のJSONログ、診断情報と機密値の除外を解説します。"
description: "標準loggingとcontextvarsを使った要求単位のJSONログ、診断情報と機密値の除外を解説します。"
permalink: /ja/python/python-structured-logging-correlation-id/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:43:20 +0900
last_modified_at: 2027-01-01 22:53:00 +0900
---

## エラーがどの要求で発生したか分からない場合

サーバーで複数の要求を同時に処理すると、DB検索、処理、エラーのログが混在します。ログにCorrelation IDを含めると関連するイベントをつなげ、要求の流れを追跡できます。

ログは業務データをそのまま複製する場所ではありません。個人情報、パスワード、認証トークンを不必要に記録せず、診断に必要な識別情報と状態を残します。

## 1. ContextVarとJSONログフィルタ

```python
import asyncio
import contextvars
import json
import logging

request_id = contextvars.ContextVar("request_id", default="-")

class CorrelationFilter(logging.Filter):
    def filter(self, record):
        record.request_id = request_id.get()
        return True

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "timestamp": self.formatTime(record),
            "request_id": record.request_id,
            "message": record.getMessage()
        }, ensure_ascii=False)

logger = logging.getLogger("demo")
logger.setLevel(logging.INFO)
logger.propagate = False

handler = logging.StreamHandler()
handler.addFilter(CorrelationFilter())
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)

async def handle(rid):
    token = request_id.set(rid)
    try:
        logger.info("started")
        await asyncio.sleep(0.01)
        logger.info("completed")
    finally:
        request_id.reset(token)

async def main():
    await asyncio.gather(handle("req-001"), handle("req-002"))

asyncio.run(main())
```

各非同期タスクは自分のContextのrequest_idを利用します。出力が混ざっても同一IDで開始・完了を検索できます。finallyでトークンをresetして次の作業範囲へ値を残さないようにします。

## 2. 診断項目の設計

| フィールド | 用途 |
|---|---|
| request_id | 同一要求の流れを接続 |
| operation | 処理段階を識別 |
| duration_ms | ボトルネック分析 |
| error_type | エラー分類 |
| status | 成否の分類 |

外部IDを無制限にログへ入れず、長さと形式を制限します。複数サービス間でIDを引き継ぐならトレースヘッダーの仕様と信頼境界を検討します。

## 3. 記録しない項目

このFormatterはmessageをそのまま出力します。呼び出し側が機密値を含めても自動的には保護しません。APIキー、認証トークン、個人情報を含む生入力は記録せず、必要項目だけをallowlistで許可する方針を定義します。

例外ログでも外部応答全体、ヘッダー、DB接続文字列を出力しません。本番のログアクセス権限と保存期間を確認します。

## 4. 検証

非同期要求を二つ同時に実行し、startedとcompletedに正しいIDが入るか確認します。例外経路でも同じIDが記録され、context.resetが実行されることを検証します。contextvarsが別プロセスや明示的スレッドプールに自動伝播するとは限りません。キューやサービス境界では必要なトレース情報を明示的に渡します。

### 実践的な拡張

単調増加時計でduration_msを追加し、生要求をログに残さないようにします。Formatterより前に機密値を除去し、失敗要求と成功要求のログを捕捉して検証します。本番ではHandlerを重複登録して指標を歪めないようにしましょう。

## 参考資料

- [Python logging](https://docs.python.org/3/library/logging.html)
- [Python contextvars](https://docs.python.org/3/library/contextvars.html)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)
