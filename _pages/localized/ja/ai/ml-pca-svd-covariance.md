---
layout: single
lang: ja
locale: ja-JP
title: "PCAの数学的原理：共分散行列の固有ベクトルとSVDによる次元削減"
excerpt: "Rayleigh商から主成分を導出し、NumPyのSVDで次元削減と再構成誤差を検証します。"
description: "Rayleigh商から主成分を導出し、NumPyのSVDで次元削減と再構成誤差を検証します。"
permalink: /ja/ai/ml-pca-svd-covariance/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 変数が多ければ情報も増えるとは限らない

100個のセンサーのうち複数が同じ物理現象を捉えるなら、それらの測定値は強く相関することがあります。主成分分析（PCA）は変数の線形結合から分散の大きい低次元部分空間を求めます。教師なし手法なのでラベル予測に重要な方向を必ず保存するわけではなく、低分散方向の異常信号が失われることもあります。

## 1. 最大分散方向の導出

中心化したn×d行列X、共分散C=XᵀX/(n-1)とし、単位ベクトルwへの射影z=Xwの分散はwᵀCwです。

```text
maximize   wᵀ C w
subject to wᵀ w = 1

L(w, λ) = wᵀ C w - λ(wᵀw - 1)
∇L = 2Cw - 2λw = 0
Cw = λw
```

最大固有値に対応する固有ベクトルが第1主成分になります。以前の主成分との直交性を条件に追加すると次の方向を得られます。Rayleigh商wᵀCw/(wᵀw)の最大値は最大固有値です。

## 2. 共分散行列を明示せずSVDで計算する

X=UΣVᵀならC=VΣ²Vᵀ/(n-1)です。Vの列ベクトルが主成分方向で、各分散は特異値の二乗をn-1で除した値になります。共分散行列を直接作らないSVDは数値安定性の面で有用なことがあります。

```python
import numpy as np

rng = np.random.default_rng(42)
a = rng.normal(size=1000)
b = 2 * a + 0.1 * rng.normal(size=1000)
X = np.column_stack([a, b])

mean = X.mean(axis=0)
centered = X - mean
U, s, Vt = np.linalg.svd(centered, full_matrices=False)

k = 1
W = Vt[:k].T
Z = centered @ W
reconstructed = Z @ W.T + mean
variance = s ** 2 / (len(X) - 1)
ratio = variance[:k].sum() / variance.sum()

sse = ((X - reconstructed) ** 2).sum()
assert np.allclose(sse, (s[k:] ** 2).sum())
print("explained variance ratio:", ratio)
print("reconstruction SSE:", sse)
```

低次元射影を元の空間へ復元したSSEは捨てた特異値の二乗和と一致します。assertは中心化データの直交PCA再構成についてこの関係を確かめています。この合成データではセンサー間の相関が強いため第1主成分が分散の大半を説明します。

## 3. 標準化と情報漏洩

センサーの単位が異なると分散の大きさが単位に由来する場合があります。その場合はPCAの前にStandardScalerを適用する方法があります。反対に元単位での分散差が重要なら標準化によって解釈が変わります。

データ分割後に学習データのみで平均、スケール、主成分を求めます。検証データに対して独立にPCAを適合させると異なる座標系になります。scikit-learnのPipelineなら交差検証foldごとに適切に前処理を学習できます。

## 4. 次元数の選択

k=1,2,…を変更し、寄与率、再構成誤差、下流タスク性能を測定します。分類なら検証分類性能を含めます。異常検出なら正常データで学習したPCAの再構成誤差が実際の異常データと区別できるか確認します。全ての異常が捉えられるわけではありません。

固有ベクトルの符号は任意であり、同じ固有値の部分空間では異なる有効基底が存在します。実装比較ではベクトルの文字通りの一致にこだわらず、射影行列や復元結果を比較します。

## 参考資料
- [NumPy linalg.svd 공식 문서](https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html)
- [scikit-learn PCA](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html)
- [Pearson, On lines and planes of closest fit (1901)](https://doi.org/10.1080/14786440109462720)
