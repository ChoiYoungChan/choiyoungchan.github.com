---
layout: single
lang: en
locale: en-US
title: "Python graphs: adjacency representations, traversal, shortest paths and visualization"
excerpt: "Learn graph representations, DFS, BFS, Dijkstra with non-negative weights, and NetworkX visualization."
description: "Learn graph representations, DFS, BFS, Dijkstra with non-negative weights, and NetworkX visualization."
permalink: /en/python/graph/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Graphs represent relationships

A graph contains vertices and edges representing entities and their relationships. Directed graphs have oriented edges, undirected graphs have symmetric connections, and weighted graphs assign costs to edges.

## 1. Representation

Adjacency matrices use V × V entries. They offer constant-time edge tests but O(V²) storage.

```python
graph = [[0, 1, 0, 1],
         [1, 0, 1, 0],
         [0, 1, 0, 1],
         [1, 0, 1, 0]]
```

Adjacency lists store each vertex's neighbors and use O(V+E) storage.

```python
graph = {0: [1, 3],
         1: [0, 2],
         2: [1, 3],
         3: [0, 2]}
```

The following traversals use this adjacency list and integer vertex indices.

## 2. Depth-first search

Explore a path before backtracking using recursion or a stack.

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

## 3. Breadth-first search

Use a FIFO queue to explore by distance in edges.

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

For these lists, DFS and BFS take O(V+E) time over the reachable graph (including visited storage). Recursive DFS can hit Python's recursion limit; use an explicit stack for deep graphs. BFS finds shortest edge-count distances in an unweighted graph.

## 4. Dijkstra's shortest path

For non-negative edge weights, a priority queue selects the least known distance.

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
                raise ValueError("negative edge weight")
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

The example assumes every neighbor is present as a key; unreachable nodes remain infinity. Validate all weights up front if input is untrusted. With a binary heap and lazy duplicate entries, complexity is commonly O((V+E) log V) for ordinary simple graphs. Negative weights require a different algorithm, e.g. Bellman-Ford.

## 5. Visualization using NetworkX

Install with python -m pip install networkx matplotlib.

```python
import networkx as nx
import matplotlib.pyplot as plt

graph = nx.Graph()
graph.add_edges_from([(0, 1), (1, 2), (2, 3), (3, 0)])
nx.draw(graph, with_labels=True)
plt.show()
```

The diagram displays four nodes and their cycle. For reproducible layouts, use nx.spring_layout(graph, seed=0).

## 6. Practice

Compare traversal of a cyclic graph and one with a disconnected node. Measure a sparse adjacency list against a matrix, and test shortest paths with a zero-weight edge.

## Reference

- [Python collections.deque](https://docs.python.org/3/library/collections.html#collections.deque)
- [NetworkX](https://networkx.org/documentation/stable/)
