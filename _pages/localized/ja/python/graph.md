---
layout: single
lang: ja
locale: ja-JP
title: "Pythonグラフ：隣接表現、探索、最短経路、可視化"
excerpt: "グラフの表現、DFS・BFS、非負重みのDijkstra法、NetworkXによる可視化を学びます。"
description: "グラフの表現、DFS・BFS、非負重みのDijkstra法、NetworkXによる可視化を学びます。"
permalink: /ja/python/graph/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## グラフは関係を表す

グラフは対象を表す頂点と関係を表す辺からなります。有向グラフの辺には方向があり、無向グラフは対称な関係を持ち、重み付きグラフは辺にコストを持ちます。

## 1. 表現方法

隣接行列にはV×Vの要素が必要です。辺の有無を定数時間で判定でき、記憶領域はO(V²)です。

```python
graph = [[0, 1, 0, 1],
         [1, 0, 1, 0],
         [0, 1, 0, 1],
         [1, 0, 1, 0]]
```

隣接リストは各頂点の隣接頂点を保存し、O(V+E)の領域を使います。

```python
graph = {0: [1, 3],
         1: [0, 2],
         2: [1, 3],
         3: [0, 2]}
```

以下の探索例はこの隣接リストと整数の頂点番号を使います。

## 2. 深さ優先探索（DFS）

再帰またはスタックを用いて進めるところまで進み、戻って別経路を調べます。

```python
def dfs(graph, start, visited):
    visited[start] = True
    print(start, end=' ')
    for neighbor in graph[start]:
        if not visited[neighbor]:
            dfs(graph, neighbor, visited)

visited = [False] * len(graph)
dfs(graph, 0, visited)
```

## 3. 幅優先探索（BFS）

FIFOキューで辺の距離順に探索します。

```python
from collections import deque

def bfs(graph, start, visited):
    queue = deque([start])
    visited[start] = True
    while queue:
        v = queue.popleft()
        print(v, end=' ')
        for neighbor in graph[v]:
            if not visited[neighbor]:
                queue.append(neighbor)
                visited[neighbor] = True

visited = [False] * len(graph)
bfs(graph, 0, visited)
```

到達可能なグラフについて隣接リストによるDFS・BFSの時間は訪問管理を含めO(V+E)です。深い再帰ではPythonの再帰上限に達するため、明示的スタックを検討します。BFSは非重み付きグラフの最短辺数を求められます。

## 4. Dijkstra法

非負の重みのグラフでは優先度付きキューで暫定最小距離の頂点を選びます。

```python
import heapq

def dijkstra(graph, start):
    distances = {node: float('inf') for node in graph}
    distances[start] = 0
    queue = [(0, start)]
    while queue:
        current_distance, current_node = heapq.heappop(queue)
        if current_distance > distances[current_node]:
            continue
        for neighbor, weight in graph[current_node].items():
            if weight < 0:
                raise ValueError("負の重み")
            distance = current_distance + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                heapq.heappush(queue, (distance, neighbor))
    return distances
```

```python
weighted = {0: {1: 2, 2: 5}, 1: {2: 1}, 2: {}}
assert dijkstra(weighted, 0) == {0: 0, 1: 2, 2: 3}
```

すべての隣接頂点がキーとして存在する前提です。到達不能な頂点は無限大のままです。信頼できない入力は重みを事前検証します。二分ヒープと重複エントリを使う通常の単純グラフでは概ねO((V+E) log V)です。負の重みがある場合はBellman-Fordなどを選びます。

## 5. NetworkXによる可視化

python -m pip install networkx matplotlibで導入します。

```python
import networkx as nx
import matplotlib.pyplot as plt

graph = nx.Graph()
graph.add_edges_from([(0, 1), (1, 2), (2, 3), (3, 0)])
nx.draw(graph, with_labels=True)
plt.show()
```

四頂点の閉路を表示します。配置の再現性にはnx.spring_layout(graph, seed=0)を利用します。

## 6. 練習

閉路を含むグラフと孤立頂点のあるグラフを比較します。疎グラフで隣接行列とリストの領域を測り、重み0の辺を含む最短経路もテストします。

## 参考資料

- [Python collections.deque](https://docs.python.org/3/library/collections.html#collections.deque)
- [NetworkX](https://networkx.org/documentation/stable/)
