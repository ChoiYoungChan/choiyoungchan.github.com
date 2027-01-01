---
layout: single
lang: ja
locale: ja-JP
title: "RAG検索精度を改善する文書分割（Chunking）と出典管理"
excerpt: "RAGの処理構造、文書分割、検索結果の出典識別、引用検証をPythonで確認します。"
description: "RAGの処理構造、文書分割、検索結果の出典識別、引用検証をPythonで確認します。"
permalink: /ja/ai/rag-chunking-source-attribution/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 文書をAIに渡しても正確な回答が出ない理由

社内規定や製品マニュアルを渡しただけで、AIが常に正しい情報を見つけられるとは限りません。全文をそのまま入力すると、無関係な情報が増えて必要な文が埋もれる場合があります。検索拡張生成（RAG）は、回答生成の前に外部文書から関連情報を検索して根拠として使用する仕組みです。

## RAGの処理フロー

```text
原本 → チャンク分割 → 検索用インデックス
質問 → 関連チャンクを検索 → 根拠をモデルに渡す
     → 出典付き回答を生成
```

返品規定の期限と例外を別々に分割すると、期限だけが検索され例外条件が欠落することがあります。

## 文書分割の三方式

| 方式 | 長所 | 注意点 |
| --- | --- | --- |
| 固定長 | 実装しやすい | 文や意味単位が途中で切れる |
| 段落・見出しベース | 文脈を保持しやすい | チャンク長が不均一 |
| 意味単位ベース | トピック間の関係を考慮可能 | 分析コストが増える |

固定長分割では前後に重複を持たせる方法もあります。ただし類似チャンクが複数選ばれないよう重複排除を行います。

## Pythonで簡易検索を実装する

架空の規定を使い、外部AI APIもベクトルDBも使いません。日本語の分割は単語境界が単純な空白ではないため、この例では文字2-gramを使います。実運用では形態素解析を検討します。

```python
documents = [
    {"id": "policy-01", "section": "返品規定",
     "text": "返品申請期間は配達完了後14日です。"},
    {"id": "policy-02", "section": "返品例外",
     "text": "開封済みの消耗品は対象外です。"},
    {"id": "policy-03", "section": "配送案内",
     "text": "配送期間は3営業日です。"}
]

def words(text):
    return {text[i:i+2] for i in range(len(text)-1)}

def retrieve(query, limit=2):
    query_words = words(query)
    ranked = []
    for doc in documents:
        score = len(query_words & words(doc["text"]))
        if score:
            ranked.append((score, doc))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [doc for _, doc in ranked[:limit]]

for doc in retrieve("返品期間は何日ですか？"):
    print(doc["id"], doc["section"], doc["text"])
```

想定される検索結果:

```text
policy-01 返品規定 返品申請期間は配達完了後14日です。
policy-03 配送案内 配送期間は3営業日です。
```

最初の文書は回答ですが、次は共通する「期間」等により取得されます。重要な例外条項が抜けています。実運用では形態素解析、BM25、埋め込み検索や混合検索を検討し、条件と例外が一緒に取得できる文書構造を設計します。閾値を上げるだけでは例外をさらに取りこぼす可能性があります。

## 回答と出典を管理する

原文を索引化する際は次のようなメタデータを保持します。

```json
{
  "document_id": "policy-2026",
  "chunk_id": "policy-2026-03",
  "section": "返品条件",
  "version": "2026-12-01",
  "page": 3
}
```

原文と共にメタデータを生成モデルへ渡すと根拠を追跡しやすくなります。ただし生成された引用が事実を保証するわけではありません。IDが検索結果に実在し、引用文が出典原文と一致することを確認します。

## 評価チェックリスト

- 検索結果に回答を含む根拠があるか。
- 条件と例外が分離されすぎていないか。
- 削除済みや古い規定が取得されないか。
- 引用IDは検索結果に実在するか。
- 根拠がない場合に未確認内容を断言しないか。

根拠ラベル付き質問で検索Recallを測定し、回答の正確性は別に評価します。チャンク分割と出典管理は、検索の問題か生成の問題かを切り分けるためにも重要です。

## 参考資料
- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, Lewis et al., 2020](https://arxiv.org/abs/2005.11401)
- [コサイン類似度と内積の違い](/ai/embedding-cosine-vs-dot-product/)
