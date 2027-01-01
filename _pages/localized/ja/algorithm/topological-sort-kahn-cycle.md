---
layout: single
lang: ja
locale: ja-JP
title: "Kahn アルゴリズムによるトポロジカルソートと循環依存検出"
excerpt: "入次数ベースの DAG 順序付けを実装し、ビルド依存の制約を検証します。"
description: "入次数ベースの DAG 順序付けを実装し、ビルド依存の制約を検証します。"
permalink: /ja/algorithm/topological-sort-kahn-cycle/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## ビルド順は名前のアルファベット順ではない

A が B に、B が C に依存するなら処理順は C→B→A です。タスクを頂点、前提タスクから後続タスクへの依存を有向辺として表します。トポロジカル順序ではすべての辺 u→v で u が v より先に現れます。有向非巡回グラフ（DAG）の場合のみ存在し、順序が一意とは限りません。

## 1. Kahn アルゴリズム

各頂点の入次数を計算し、入次数 0 の頂点をキューに入れます。取り出した頂点から出る辺を削除し、入次数が新たに 0 になった頂点もキューに追加します。

```python
from collections import deque

def topological_sort(n, edges):
    graph = [[] for _ in range(n)]
    indegree = [0] * n

    for u, v in edges:
        graph[u].append(v)
        indegree[v] += 1

    queue = deque(i for i in range(n) if indegree[i] == 0)
    order = []

    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)

    if len(order) != n:
        raise ValueError("cyclic dependency")
    return order
```

頂点番号は 0 から n−1 の整数と仮定します。多重辺は入次数と隣接リストの両方に反映され、一つずつ削除されます。実データの頂点番号と重複方針は入力時に検証します。

## 2. 実例と反例

```python
edges = [(0, 2), (1, 2), (2, 3)]
order = topological_sort(4, edges)
position = {v: i for i, v in enumerate(order)}
assert all(position[u] < position[v] for u, v in edges)

try:
    topological_sort(3, [(0, 1), (1, 2), (2, 0)])
except ValueError:
    print("cycle detected")
else:
    raise AssertionError("cycle was not detected")
```

最初のグラフでは 0 と 1 のどちらが先でも有効です。特定の順序配列との一致ではなく、各辺について相対順序が保たれていることを検証します。

## 3. 循環があるとなぜ停止するのか

閉路上の頂点には閉路内の前提辺が少なくとも一つ残っています。入次数 0 の頂点しか削除しないので、キューが空なのに未処理頂点が残れば閉路が存在します。一方 DAG の非空部分グラフには必ず入次数 0 の頂点があります。存在しなければ前提辺をたどるうちに有限頂点のいずれかを再訪し、閉路ができます。

未処理の全頂点が閉路の一部とは限りません。閉路に依存する後続頂点も残るため、正確な構成員を調べるには強連結成分や DFS による閉路復元が必要です。

## 4. 計算量と用途

各頂点は最大一回キューに入り、各辺も一回処理されます。時間・空間 O(V+E)。小さい頂点番号を優先して決定的な順序を得るなら deque の代わりに最小ヒープを使い O(E+V log V) となります。

依存ビルド、ETL（取り込み→変換→分析）、プロジェクト管理などに利用できます。並列スケジューラでは独立した入次数 0 のタスクを同時実行できますが、共有資源、失敗時の処理、同時実行制限は別の設計が必要です。

## 参考資料

- [Python graphlib TopologicalSorter](https://docs.python.org/3/library/graphlib.html)
- [Kahn, Topological sorting of large networks (1962)](https://doi.org/10.1145/368996.369025)
