---
layout: single
lang: ja
locale: ja-JP
title: "埋め込み検索のコサイン類似度と内積：順位が変わる理由"
excerpt: "ベクトルの大きさが内積とコサイン類似度に与える影響をPythonで比較します。"
description: "ベクトルの大きさが内積とコサイン類似度に与える影響をPythonで比較します。"
permalink: /ja/ai/embedding-cosine-vs-dot-product/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 同じ埋め込みでも検索順位が異なる理由

文書検索、推薦、RAGではテキストや画像を数値ベクトル（埋め込み）にして類似度を求めます。同一ベクトルでも採用する類似度によって検索順位が変化します。

## 内積とコサイン類似度

```text
A · B = a1 × b1 + a2 × b2
cos(A, B) = (A · B) / (||A|| × ||B||)
```

内積は方向と大きさ両方の影響を受けます。コサイン類似度は内積を各ベクトルの長さの積で除算し方向の一致を測ります。同方向で1、直交で0、反対方向で-1です。ゼロベクトルは分母が0なので別途処理します。

## Python例

実モデルの出力ではなく説明用の合成ベクトルです。

```python
from math import sqrt

def dot(a, b):
    if len(a) != len(b):
        raise ValueError("Vector dimensions must match")
    return sum(x * y for x, y in zip(a, b))

def norm(a):
    return sqrt(dot(a, a))

def cosine(a, b):
    length = norm(a) * norm(b)
    if length == 0:
        raise ValueError("Zero vector is not supported")
    return dot(a, b) / length

query = [1, 0]
documents = {
    "文書A": [1, 0],
    "文書B": [3, 4],
    "文書C": [0, 2]
}

for name, vector in documents.items():
    print(name, f"dot={dot(query, vector):.2f}",
          f"cosine={cosine(query, vector):.2f}")
```

想定結果：

```text
文書A dot=1.00 cosine=1.00
文書B dot=3.00 cosine=0.60
文書C dot=0.00 cosine=0.00
```

内積ではBが優先されますが、コサイン類似度ではクエリと完全に同方向のAが上位になります。

| 指標 | 1位 | 2位 | 3位 |
| --- | --- | --- | --- |
| 内積 | B | A | C |
| コサイン類似度 | A | B | C |

## 正規化すると同じになる理由

L2正規化で長さを1にするとコサイン類似度の分母が1です。以下を追加します。

```python
def normalize(vector):
    length = norm(vector)
    if length == 0:
        raise ValueError("Zero vector is not supported")
    return [x / length for x in vector]

print(dot(normalize([1, 0]), normalize([3, 4])))
```

結果は0.6です。両ベクトルが正規化済みなら内積とコサイン類似度は一致します。単位ベクトルの場合はユークリッド距離の二乗も2-2cosineとなるので、距離の昇順と類似度の降順で同じ順位を得られます。ただし微小な浮動小数点誤差は生じ得ます。

## 実際の検索システムでの注意

埋め込みモデルが推奨する距離・類似度を確認してください。ベクトルの大きさ自体が学習された意味を持つことがあり、無条件の正規化は品質低下につながる場合があります。クエリと文書に同じモデル・前処理・正規化を用い、モデル変更時には索引再構築が必要か判断します。

モデル間のスコアを直接比較したり特定閾値以上なら必ず意味が同じと判断したりしないでください。ラベル付きの実クエリでRecall@kやMRRなどを測定します。類似度は順位の指標であり、正解確率として校正されているわけではありません。

## 参考資料
- [scikit-learn: cosine_similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)
- [業務AIの正解データセット評価](/ai/llm-extraction-golden-dataset-evaluation/)
