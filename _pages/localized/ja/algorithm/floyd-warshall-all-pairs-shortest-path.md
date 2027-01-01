---
layout: single
lang: ja
locale: ja-JP
title: "Floyd-Warshall 法：全点対最短経路と負閉路の影響"
excerpt: "動的計画法の漸化式、O(V³) の計算量、負閉路の影響を検証します。"
description: "動的計画法の漸化式、O(V³) の計算量、負閉路の影響を検証します。"
permalink: /ja/algorithm/floyd-warshall-all-pairs-shortest-path/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:41:31 +0900
last_modified_at: 2027-01-01
---

## すべての始点・終点ペアの距離が必要な場合

頂点数が比較的少なく辺が多いネットワークでは、任意の二頂点間の最短距離を高速に問い合わせたいことがあります。Floyd-Warshall 法は全点対の距離を求め、負の辺も扱います。ただし負閉路の影響は別途処理が必要です。

## 1. 動的計画法の漸化式

D^(k)[i][j] を中間頂点に 0 から k までを許可したときの i→j の最小費用と定義します。

```text
D^(k)[i][j] = min(D^(k-1)[i][j],
                  D^(k-1)[i][k] + D^(k-1)[k][j])
```

最適経路は k を通らないか、i→k と k→j に分解できます。負閉路がなければ、繰り返し訪問する頂点を取り除いても費用が増加しない最短単純経路を考えられます。

## 2. 実装

```python
from math import inf

def floyd_warshall(n, edges):
    d = [[inf] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)

    for k in range(n):
        for i in range(n):
            if d[i][k] == inf:
                continue
            for j in range(n):
                if d[k][j] != inf:
                    d[i][j] = min(d[i][j], d[i][k] + d[k][j])

    # 負閉路を経由できる組に有限の最短経路は存在しない。
    negative = [k for k in range(n) if d[k][k] < 0]
    affected = [
        (i, j)
        for i in range(n)
        for j in range(n)
        if any(d[i][k] != inf and d[k][j] != inf for k in negative)
    ]
    for i, j in affected:
        d[i][j] = -inf
    return d

d = floyd_warshall(3, [(0, 1, 4), (1, 2, -2), (0, 2, 8)])
assert d[0][2] == 2
assert d[2][0] == inf

bad = floyd_warshall(4, [(0, 1, 1), (1, 2, -3), (2, 1, 1)])
assert bad[0][2] == -inf
assert bad[3][3] == 0
```

多重辺は最小の重みで初期化します。k のループを一番外側に置くことが重要です。k は許可する中間頂点集合を表すため任意にループ順を変えると不変条件が壊れます。到達不能な組は正の無限大のままです。テストでは二辺を経由する安価な経路、戻れない組、負閉路の影響を検証しています。

## 3. 負閉路の検出

対角要素 d[k][k] が負なら、k を始終点とした負の閉じた経路が存在します。i からその頂点へ到達でき、さらに j に到達可能な場合、i→j の結果を負の無限大とします。負閉路が一つあるだけで全組が影響を受けるわけではありません。非連結成分は独立した結果を保ちます。この実装では到達可能性と負閉路のマークを混同しないように、書き換え前に影響組を収集します。

## 4. 計算量と代替

基本時間 O(V³)、距離行列 O(V²)。影響する組の判定も最悪 O(V³)、affected リストは O(V²)。より大きな疎グラフでは、非負重みなら Dijkstra 法の反復、負の辺があって負閉路がない場合は Johnson 法などを検討できます。経路復元には次の頂点または前の頂点を保存します。負の無限大となる組は有限経路の復元対象外です。

## 5. 検証

小さな負閉路のないグラフで各始点から Bellman-Ford 法を実行し、対応する各行と比較します。非連結頂点、多重辺、重み 0、負の自己ループ、負閉路の影響を受けない成分も検証します。

## 参考資料

- [Floyd, Algorithm 97: Shortest Path (1962)](https://doi.org/10.1145/367766.368168)
- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
