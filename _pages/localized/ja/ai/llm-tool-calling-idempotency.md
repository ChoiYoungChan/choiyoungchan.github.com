---
layout: single
lang: ja
locale: ja-JP
title: "LLM Tool Callingを安定させる：冪等性キーと実行状態マシン"
excerpt: "再試行やタイムアウト後の重複処理を冪等性キーと状態管理で防ぐPython実装を解説します。"
description: "再試行やタイムアウト後の重複処理を冪等性キーと状態管理で防ぐPython実装を解説します。"
permalink: /ja/ai/llm-tool-calling-idempotency/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 同じツールをAIエージェントが二回呼ぶと？

AIエージェントはTool CallingまたはFunction Callingで検索、データ参照、報告書生成などを依頼します。報告書の実行結果が届く前にネットワークが切れると、再試行が必要でも既に作成済みの報告書が重複する可能性があります。外部サービスへのレコード追加なら重複データを生じます。

## Tool Callingの流れ

```text
ユーザー要求
  → モデルがツールを選択
  → アプリケーションが引数と要求を検証
  → 実際にツールを実行
  → 結果をモデルへ返す
  → 次の作業または最終回答
```

モデルが実行要求を出しただけでは成功の証拠になりません。実際の結果はアプリケーションが管理します。

## 冪等性（Idempotency）

同じ論理的作業を何度繰り返しても、初回成功後に意図した効果が変わらないことです。JOB-001の報告書が作成済みなら、新規作成せず既存結果を返します。

## Pythonによる概念実証

```python
jobs = {}
created_documents = []

def create_report(job_id, title):
    # 同一作業IDが存在する場合は既存結果を返す。
    if job_id in jobs:
        existing = jobs[job_id]
        if existing["title"] != title:
            raise ValueError("Job ID already used with other input")
        return existing

    result = {
        "job_id": job_id,
        "title": title,
        "status": "SUCCEEDED",
        "document_id": f"DOC-{len(created_documents) + 1}"
    }
    created_documents.append(result["document_id"])
    jobs[job_id] = result
    return result

first = create_report("JOB-001", "品質報告書")
second = create_report("JOB-001", "品質報告書")

print(first["document_id"])
print(second["document_id"])
print("Created:", len(created_documents))
```

想定結果：

```text
DOC-1
DOC-1
Created: 1
```

二回要求しても作成文書は一つです。同一IDに異なるタイトルを指定した場合にはエラーにします。冪等性キーは通信試行ごとではなく論理的な業務操作ごとに割り当てます。

## 状態マシンによる実行管理

| 状態 | 意味 |
| --- | --- |
| PENDING | 実行待ち |
| RUNNING | 実行中 |
| SUCCEEDED | 結果確認済み |
| FAILED | 失敗確認済み |
| UNKNOWN | 実際の結果が未確認 |

```text
PENDING → RUNNING → SUCCEEDED
                  ├→ FAILED
                  └→ UNKNOWN
```

UNKNOWNは重要です。外部サービスが処理しても応答できない場合があります。即座に失敗と扱い再試行する前に、既存の業務IDや外部実行記録から確認してください。

## 実運用設計

メモリ上の例は再起動でデータが消え、同時要求の重複も防げません。実運用では次を行います。

- 業務IDにデータベースのUnique Constraintを設定。
- 状態、入力ハッシュ、実行結果を永続化。
- 原子的状態遷移で複数workerによる同一作業の取得を防止。
- 外部サービスが対応する場合、同一作業の再試行には同じ冪等性キーを使う。
- 不明な結果を照合してから再試行。

外部サービスが冪等性に対応せず、ローカルトランザクションが外部副作用を包含できなければ完全なexactly-once実行は保証できません。モデルのツール選択能力とシステムの実行信頼性は別の問題です。

## 参考資料
- [OpenAI API: Function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [Python SQLiteトランザクションとロールバック](/python/python-sqlite3-transaction-rollback/)
