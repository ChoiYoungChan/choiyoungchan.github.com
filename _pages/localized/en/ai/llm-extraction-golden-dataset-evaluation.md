---
layout: single
lang: en
locale: en-US
title: "Evaluate AI extraction accuracy with golden datasets, precision and recall"
excerpt: "Evaluate extracted fields with verified expected results, exact field-value comparison and reproducible Python metrics."
description: "Evaluate extracted fields with verified expected results, exact field-value comparison and reproducible Python metrics."
permalink: /en/ai/llm-extraction-golden-dataset-evaluation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Valid output format is not the same as correct output

AI can extract expiration dates from contracts or product SKUs and prices from catalogs. Even if the output conforms to the expected schema, its content can be wrong. A document extraction system needs task-specific metrics that compare predictions with verified truth.

## Build a golden dataset

A golden dataset contains inputs paired with validated expected results. For a fictional catalog:

| Source | Expected |
| --- | --- |
| A001 / KRW 12,000 | SKU=A001, price=12000 |
| A002 / price not specified | SKU=A002, no price |
| Example product name | No SKU, no price |

The model must not invent missing values. Include negative cases explicitly.

## Precision and recall

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
```

TP is a correctly extracted field; FP a returned incorrect item; FN a missing expected item. Low precision means inaccurate information could enter downstream records. Low recall means many correct values remain missing.

## Python evaluation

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

Expected:

```text
TP=3, FP=2, FN=0
Precision=0.60
Recall=1.00
F1=0.75
```

Recall is 100% because all true fields were recovered, but precision is 60% because the system invented a price and SKU. The example micro-averages exact field/value pairs across documents. Normalize agreed formats before comparison (for example, price strings with and without commas); do not normalize away semantically meaningful errors. Wrong field values should count as both a false positive and a false negative when an expected value exists.

## Extend the metrics to RAG

Suppose relevant document IDs are {doc1,doc3} and retrieval returns {doc1,doc2,doc3}: precision =2/3, recall=2/2. For top-K evaluation report Precision@K and Recall@K; for ranking add MRR or nDCG. High retrieval quality does not guarantee the generated answer is supported, so evaluate answer attribution separately.

## Construct representative tests

Include empty fields, several dates in one document, equivalent product formats, questions without answers, and low-resolution scans. Repeatedly tuning to one test set can overfit that set, so separate improvement data from final validation. Track required-field accuracy, invention rate and precision/recall in production. Also report per-field errors: an incorrect billing amount can be much more expensive than a harmless punctuation difference.

## References
- [scikit-learn: Precision-Recall](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html)
- [AI JSON output validation](/ai/ai-json-output-validation/)
