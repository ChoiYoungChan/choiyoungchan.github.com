---
layout: single
lang: ja
locale: ja-JP
title: "LLMのコンテキストウィンドウとトークン予算：長い会話・文書入力の最適化"
excerpt: "トークンとコンテキストの違いを整理し、重要情報を優先するPythonの予算配分例を解説します。"
description: "トークンとコンテキストの違いを整理し、重要情報を優先するPythonの予算配分例を解説します。"
permalink: /ja/ai/llm-context-window-token-budget/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 会話を長く保持するほど入力が増える理由

AI業務自動化では何度も会話するにつれて処理入力が増加することがあります。会話履歴だけでなく参考資料、ツール定義、検索結果も含まれるためです。効率的な管理にはコンテキストウィンドウとトークンを区別する必要があります。

## コンテキストウィンドウとトークン

トークンはモデルの入力処理単位です。一語が一つまたは複数のトークンになるので文字数・単語数・トークン数は異なります。コンテキストウィンドウは一回の要求で処理できる情報量をトークンで表したものです。入力、出力、推論トークンなど個別の上限が設けられる場合もあります。同じ文書の再送は入力処理量を増やし、実際の費用は料金とキャッシュ方式によって変わります。

## トークンの予算管理

アプリケーションで仮に6,000トークンを割り当てる例です。

| 項目 | トークン数 |
| --- | ---: |
| 固定指示 | 500 |
| 現在の依頼 | 300 |
| 重要な作業記録 | 700 |
| 検索文書 | 2,500 |
| 出力の確保 | 1,500 |
| 余裕 | 500 |

モデル自体の上限とは別の予算です。重要な指示と現在の依頼を先に確保し、残りへ関連性の高い資料を配置します。

## Pythonによる選択例

トークン数は事前に計算済みと仮定します。本番では対象モデルのtokenizerで測定してください。

```python
documents = [
    {"id": "A", "tokens": 800, "relevance": 0.95},
    {"id": "B", "tokens": 1700, "relevance": 0.90},
    {"id": "C", "tokens": 900, "relevance": 0.80},
    {"id": "D", "tokens": 400, "relevance": 0.60},
]

def select_documents(items, limit):
    selected = []
    used = 0
    for item in sorted(
        items, key=lambda x: x["relevance"], reverse=True
    ):
        if used + item["tokens"] <= limit:
            selected.append(item["id"])
            used += item["tokens"]
    return selected, used

selected, used = select_documents(documents, 2500)
print("Selected:", selected)
print("Used:", used)
```

想定結果：

```text
Selected: ['A', 'B']
Used: 2500
```

貪欲法で関連度順に選択するとAとBの合計が2,500となります。長すぎる高スコア文書のせいでより有用な組み合わせを逃すことがあるため、文書分割・再順位付け・ナップサック最適化などを検討します。関連度だけで根拠の質が加算的に増えるわけではないので、出典の多様性も意識します。

## 実際のトークン数を測定する

```bash
pip install tiktoken
```

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")
text = "本日の契約書レビュー結果です。"
print(len(encoding.encode(text)))
```

実際のモデルに対応するencodingを選びます。メッセージ構造やツール定義が追加するオーバーヘッドによりAPI報告の入力トークン数と単純な文字列計測は異なります。

## 長い会話の情報を効率的に保つ

- 変わらない目標や重要な制約を削除しない。
- 完了済み作業は詳細ログの代わりに結果と参照IDで記録。
- 長文を毎回送らず必要部分を検索。
- 実行結果は要約または別の保存領域に保持。
- 出力のためのトークンを確保。

要約だけに頼ると例外、数値、条件が欠落する可能性があります。原本や検証済み結果へのアクセスを維持してください。最適化の目的は情報量の無条件削減ではなく、正確性に必要な情報を残して無駄な反復を減らすことです。

## 参考資料
- [OpenAI API: Conversation state](https://developers.openai.com/api/docs/guides/conversation-state)
- [OpenAI tiktoken](https://github.com/openai/tiktoken)
- [RAG文書分割と出典管理](/ai/rag-chunking-source-attribution/)
