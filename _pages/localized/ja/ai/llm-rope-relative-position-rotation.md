---
layout: single
lang: ja
locale: ja-JP
title: "RoPE回転位置埋め込み：相対位置Attentionとコンテキスト外挿の数学"
excerpt: "2次元回転行列からRoPEの相対位置特性を導き、位相と不変性、長文外挿の限界を実験します。"
description: "2次元回転行列からRoPEの相対位置特性を導き、位相と不変性、長文外挿の限界を実験します。"
permalink: /ja/ai/llm-rope-relative-position-rotation/
author_profile: true
sidebar_main: true
tags:
  - "RoPE"
  - "Transformer"
  - "Attention"
  - "Positional Embedding"
  - "LLM"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "この記事の内容"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## なぜTransformerに位置情報が必要なのか
位置情報を含まないトークン表現への自己Attentionは順列に対して同変である。因果マスクは未来トークンへの参照を禁止するが、距離を直接符号化するわけではない。RoPE（Rotary Position Embedding）はQueryとKeyの次元ペアを位置に応じて回転させる。位置ベクトルを加算せず、内積に相対位置情報を含める点が重要である。

## 1. 回転行列から相対位置特性を導く
2次元回転行列 R(φ) は1行目が (cosφ, −sinφ)、2行目が (sinφ, cosφ) である。直交行列なので R(φ)^T=R(−φ)、R(a)R(b)=R(a+b) が成り立つ。

位置mのquery qと位置nのkey kを同じ角周波数ωで回転させると、内積は (R(mω)q)^T(R(nω)k)=q^TR((n−m)ω)k となる。絶対位置2つではなく相対オフセット n−m がベクトルの方向と結合する。回転によりL2ノルムは保存される。

ヘッド次元dが偶数なら、次元ペア i=0,...,d/2−1 ごとに周波数ω_i=θ^(−2i/d)を割り当て、ブロック対角行列を構成する。θ=10000はよく使われる値だが、全モデルで共通というわけではない。スコアは相対位相を持つペア内積の和であり、その後√dによるスケーリング、マスク、softmaxを適用する。

## 2. 実験：絶対位置の移動と相対オフセット
下記の実装では隣接次元をペアとする。(m,n)=(2,5)、(102,105)、(10002,10005)は同じ相対距離3を持つ。固定されたq、kについて回転後の内積が同一となり、相対回転による計算と一致することを確認する。相対距離を変えると、複数の周波数が混在するためスコアは単調に減少せず変動する。RoPEだけで近いトークンが必ず優先されると解釈してはならない。


![RoPE回転位置埋め込み：相対位置Attentionとコンテキスト外挿の数学](/assets/images/ai-advanced/20270102/llm-rope-relative-position-rotation.svg)

### 再現可能なPython実験

```python
from math import cos, sin, isclose

def rotate(x, pos, base=10000.0):
    d = len(x)
    assert d % 2 == 0
    out = []
    for i in range(0,d,2):
        angle = pos * base**(-i/d)
        a,b = x[i:i+2]
        c,s = cos(angle),sin(angle)
        out.extend([a*c-b*s, a*s+b*c])
    return out

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

q = [1.0, 0.5, -0.2, 0.7]
k = [0.4, -0.1, 0.9, 0.3]
for m,n in [(2,5),(102,105),(10002,10005)]:
    lhs = dot(rotate(q,m), rotate(k,n))
    rhs = dot(q,rotate(k,n-m))
    print(m,n,round(lhs,6),round(rhs,6))
    assert isclose(lhs,rhs,abs_tol=1e-9)
assert isclose(dot(q,q),dot(rotate(q,123),rotate(q,123)))
for offset in [1,32,512,4096]:
    print("offset",offset,"score",round(dot(q,rotate(k,offset)),4))
```

実行結果（Python標準ライブラリ、固定乱数シード）:

```text
2 5 -0.253478 -0.253478
102 105 -0.253478 -0.253478
10002 10005 -0.253478 -0.253478
offset 1 score 0.4784
offset 32 score 0.7029
offset 512 score -0.9466
offset 4096 score -0.0089
```

## 3. 長文コンテキストの外挿が別問題となる理由
相対位置の等式は大きな位置でも数学的に成立する。しかし学習済みのqueryとkeyは訓練時に観測した位相パターンに適応している。非常に大きな相対オフセットは学習範囲外の位相の組み合わせを生み出す。長文対応の位置補間や周波数調整はモデルと学習方法ごとに検証が必要である。

長文の次トークン損失のみの評価は不十分である。文書中盤・末尾からの情報検索、異なる距離での質問、遅延、KVキャッシュ容量を測定する。位置符号化によってAttentionの計算量自体が消えるわけではない。

## 4. 実装上の注意点
- 隣接次元ペアと前半・後半ペアではテンソルレイアウトが異なるため、元モデルの学習済み重みの規則に合わせる。
- 自己回帰デコード中に位置IDを0へ戻すと、新queryとキャッシュ内keyの位置が整合しない。正しい位置を継続する。
- padding、因果マスク、位置IDを分けて扱う。回転そのものは未来トークンへの参照を禁止しない。
- 単体回転テストに加え、参照モデルとトークンごとのAttention logitsを比較し、インデックスと精度の異常を検出する。

回転の群構造を使い、queryとkeyの内積に相対位置を表現することがRoPEの核心である。

## 参考論文

- [Su et al., RoFormer: Enhanced Transformer with Rotary Position Embedding (2021)](https://arxiv.org/abs/2104.09864)
