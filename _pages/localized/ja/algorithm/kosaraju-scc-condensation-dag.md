---
layout: single
lang: ja
locale: ja-JP
title: "Kosaraju法：強連結成分と縮約DAGを求める"
excerpt: "有向グラフを終了順序と転置グラフの2回の探索で分割し、縮約DAGを実装する。"
description: "有向グラフを終了順序と転置グラフの2回の探索で分割し、縮約DAGを実装する。"
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /ja/algorithm/kosaraju-scc-condensation-dag/
---

モジュールAがBに依存し、BもAに依存するなら、両者は相互に到達できる集団を作る。トポロジカルソートは閉路を検出できるが、どの頂点が最大の相互到達可能な集団なのかを直接示さない。強連結成分（SCC）がその分割を与える。

![有向グラフを終了順序と転置グラフの2回の探索で分割し、縮約DAGを実装する。](/assets/images/coding/2027-01-02-kosaraju-scc-condensation-dag-ja.svg)

## 1. 終了時刻と転置グラフ

有向グラフGでDFSを行い、探索の終了時に頂点を記録する。全ての辺u→vをv→uへ反転したGᵀを構築する。終了時刻が大きい頂点からGᵀをDFSし、割り当て済みの頂点を飛ばす。各探索で訪れた集合が一つのSCCとなる。

なぜ正しいのか。SCCを一頂点へ縮約したグラフに閉路があれば、その閉路上のSCCは全て相互到達でき、一つに合併すべきことになる。異なるSCCを結ぶ辺C→Dがあれば、最初のDFSでmax finish(C)>max finish(D)が成り立つ。Cを先に訪れればDが先に終了し、Dを先に訪れてもCへ到達できないためDは先に終了する。したがって終了時刻が最大の未割当SCCは、他の未割当SCCから入る辺を持たない。転置グラフでは外へ出ることができず、二回目のDFSで正確に一つのSCCを得る。

## 2. 反復型DFSの実装

Python 3で実行する。再帰上限を避けるため、(頂点, 隣接先のiterator)のスタックで再帰DFSの終了順を再現する。発見順ではなく終了順を記録することが重要である。

```python
def scc(n, edges):
    g = [[] for _ in range(n)]
    gt = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v)
        gt[v].append(u)

    seen = [False] * n
    order = []
    for start in range(n):
        if seen[start]:
            continue
        seen[start] = True
        stack = [(start, iter(g[start]))]
        while stack:
            u, neighbors = stack[-1]
            v = next(neighbors, None)
            if v is None:
                order.append(u)
                stack.pop()
            elif not seen[v]:
                seen[v] = True
                stack.append((v, iter(g[v])))

    component = [-1] * n
    groups = []
    for start in reversed(order):
        if component[start] != -1:
            continue
        index = len(groups)
        group = []
        stack = [start]
        component[start] = index
        while stack:
            u = stack.pop()
            group.append(u)
            for v in gt[u]:
                if component[v] == -1:
                    component[v] = index
                    stack.append(v)
        groups.append(sorted(group))

    dag = {(component[u], component[v]) for u, v in edges
           if component[u] != component[v]}
    return groups, dag

edges = [(0, 1), (1, 0), (1, 2), (2, 3),
         (3, 4), (4, 2), (4, 5)]
groups, dag = scc(6, edges)
assert groups == [[0, 1], [2, 3, 4], [5]]
assert dag == {(0, 1), (1, 2)}
print(groups, sorted(dag))
```

**期待される出力**

```text
[[0, 1], [2, 3, 4], [5]] [(0, 1), (1, 2)]
```

## 3. 計算量と縮約辺

頂点と辺を定数回ずつ処理するので探索の時間はO(V+E)、隣接リストと状態配列の空間もO(V+E)である。この例は表示を整えるため各グループをsortedしており、最悪O(V log V)の追加コストを持つ。不要ならソートを削除する。

元の辺の両端が異なる成分IDに属する場合、縮約辺を追加する。setで重複辺を除去する。得られたDAGをトポロジカルソートすれば循環依存グループ単位の処理順序を選択できる。成分IDは探索順に依存するため永続的な識別子として使わない。

## 4. テストと実務応用

- 辺が存在しないグラフは各頂点が単独のSCCとなる。
- 一方向の鎖は各頂点が単独、一つの閉路では全頂点が一つのSCCとなる。
- 自己ループや重複辺を入れても分割は変わらない。
- 非連結や空のグラフで全頂点がちょうど一度割り当てられることを確認する。

モジュール依存関係、ビルドグラフの循環グループ、デッドロック候補の識別に有用である。ただし相互到達可能であること自体が、全システムで実際のデッドロックを意味するわけではない。

## 参考資料

- [Algorithm / Strongly Connected Components](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.kosaraju_strongly_connected_components.html)
