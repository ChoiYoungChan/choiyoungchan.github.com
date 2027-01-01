---
layout: single
lang: ja
locale: ja-JP
title: "Golden Datasetによる業務AIの抽出精度評価：PrecisionとRecall"
excerpt: "正解データセット、フィールド・値の比較とPythonによるPrecision・Recallで抽出性能を評価します。"
description: "正解データセット、フィールド・値の比較とPythonによるPrecision・Recallで抽出性能を評価します。"
permalink: /ja/ai/llm-extraction-golden-dataset-evaluation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 正常な出力形式と内容の正確さは別問題

AIで契約書から満了日を抽出したり商品リストからSKUや価格を分類したりできます。しかし毎回正しい形式で結果が返ることは、内容も正確であることを意味しません。文書抽出システムには検証済み正解とモデル出力を比較するタスク固有の基準が必要です。

## Golden Datasetの準備

Golden Datasetとは入力と検証済み期待結果を組み合わせたデータセットです。架空の商品一覧なら次のようになります。

| 原本 | 正解 |
| --- | --- |
| A001 / 12,000ウォン | SKU=A001、価格=12000 |
| A002 / 価格未記載 | SKU=A002、価格なし |
| 例示商品名 | SKUなし、価格なし |

欠落値をモデルが勝手に生成してはいけないことも明示的にテストします。

## PrecisionとRecall

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
```

TPは正しく抽出した項目、FPは返したが誤っている項目、FNは抽出すべきだったが欠落した項目です。Precisionが低いと誤情報が後工程に保存され、Recallが低いと正しいデータが取りこぼされます。

## Pythonによる抽出評価

```python
expected = [
    {("sku", "A001"), ("price", "12000")},
    {("sku", "A002")},
    set()
]

predicted = [
    {("sku", "A001"), ("price", "12000")},
    {("sku", "A002"), ("price", "18000")},
    {("sku", "A003")}
]

if len(expected) != len(predicted):
    raise ValueError("Each document must have a prediction")

tp = fp = fn = 0
for truth, output in zip(expected, predicted):
    tp += len(truth & output)
    fp += len(output - truth)
    fn += len(truth - output)

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

print(f"TP={tp}, FP={fp}, FN={fn}")
print(f"Precision={precision:.2f}")
print(f"Recall={recall:.2f}")
print(f"F1={f1:.2f}")
```

想定結果：

```text
TP=3, FP=2, FN=0
Precision=0.60
Recall=1.00
F1=0.75
```

全正解を抽出したためRecallは100%ですが、原本にない価格とSKUも生成したためPrecisionは60%です。このコードは文書をまたいでフィールド・値ペアをmicro集計します。桁区切りなど合意された書式は標準化してから比較し、意味のある誤りは消さないでください。期待値がある項目の値を間違えた場合にはFPとFNの両方に計上します。

## RAG検索への応用

関連文書IDが{doc1,doc3}で検索結果が{doc1,doc2,doc3}ならPrecision=2/3、Recall=2/2です。上位K件を評価するPrecision@K、Recall@Kや順位を考慮するMRR、nDCGも使えます。ただし検索が正確でも生成回答の根拠一致は別に評価します。

## 代表的なテストを作る

空のフィールド、複数日付がある文書、表記の異なる同一商品、正解なし質問、低解像度のスキャンを含めます。同じ評価データに最適化し続けると過学習するため、改善用と最終検証用は分離します。実運用ではPrecision・Recall、必須項目の正確性、存在しない値の生成率を確認します。項目ごとのコストも重要であり、請求額の誤りは句読点の違いより深刻です。

## 参考資料
- [scikit-learn: Precision-Recall](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html)
- [AIのJSON応答検証](/ai/ai-json-output-validation/)
