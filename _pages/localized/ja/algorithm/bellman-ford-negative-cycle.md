---
layout: single
lang: ja
locale: ja-JP
title: "Bellman-Ford 法：負の辺を含む最短経路と負閉路の検出"
excerpt: "辺の緩和と経路長の不変条件を Python の例で理解します。"
description: "辺の緩和と経路長の不変条件を Python の例で理解します。"
permalink: /ja/algorithm/bellman-ford-negative-cycle/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Dijkstra 法だけでは解けない最短経路

A→B の費用が 2、A→C が 5、C→B が −10 とします。通常の Dijkstra 法は B を費用 2 で確定し、真の最短経路 A→C→B の −5 を見逃す場合があります。Bellman-Ford 法は始点から到達可能な負閉路がなければ、負の辺を含むグラフでも最短距離を求められます。

## 1. 辺の緩和

重み w の辺 u→v に対し dist[v] = min(dist[v], dist[u] + w) と更新します。始点のみ距離 0、他は無限大に設定します。全辺を一巡するごとに、少なくとも巡回回数以下の辺数を持つ経路が考慮されます。到達可能な負閉路がない最短単純経路の辺数は最大 V−1 なので、V−1 回の緩和で十分です。

## 2. 実装

```python
from math import inf

def bellman_ford(n, edges, start):
    dist = [inf] * n
    dist[start] = 0

    for _ in range(n - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] != inf and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                updated = True
        if not updated:
            break

    negative_cycle = any(
        dist[u] != inf and dist[u] + w < dist[v]
        for u, v, w in edges
    )
    return dist, negative_cycle

edges = [(0, 1, 2), (0, 2, 5), (2, 1, -10)]
assert bellman_ford(3, edges, 0) == ([0, -5, 5], False)

# 重み合計 −1 の閉路 1→2→1。
assert bellman_ford(3, [(0, 1, 1), (1, 2, 2), (2, 1, -3)], 0)[1]
# 始点から到達不能な負閉路は検出対象外。
assert not bellman_ford(3, [(1, 2, -2), (2, 1, 1)], 0)[1]
```

負の辺、重み合計 −1 の到達可能な負閉路、到達不能な負閉路を assert で区別しています。この実装は負閉路の有無を返しますが、影響を受ける頂点を個別には分類しません。負閉路検出時にすべての距離を有効な最短距離として使ってはいけません。

## 3. 負閉路の意味

重み合計が負の閉路を反復するたびに経路費用が小さくなります。始点から閉路へ到達でき、そこから目的地へ移動できるなら有限な最小費用は存在しません。V−1 回の緩和後にも改善される辺の終点からグラフ探索を始め、後続の影響頂点を負の無限大としてマークできます。グラフ全体の負閉路を探すなら、全頂点へ重み 0 で接続する仮想始点を使います。

## 4. 計算量と選択

- 時間 O(VE)：最大 V−1 回の全辺走査。
- 距離配列 O(V)、入力辺 O(E)。
- 変更のない一巡で早期終了。
- 重みが非負なら通常は優先度付きキューでの Dijkstra 法が適切です。
- DAG なら負の辺があってもトポロジカル順序で O(V+E) の最短経路計算が可能です。

## 5. 検証

小さなランダムグラフで Floyd-Warshall 法と比較し、負閉路のない場合に有限距離を比較します。非連結頂点、多重辺、重み 0、負の自己ループも含めます。Python の整数は任意精度ですが、固定長整数の言語では INF と重みの加算前に範囲を確認します。

## 参考資料

- [MIT OpenCourseWare 6.006: Bellman-Ford](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/resources/lecture-17-bellman-ford/)
- [Bellman, On a routing problem (1958)](https://doi.org/10.1090/qam/102435)
