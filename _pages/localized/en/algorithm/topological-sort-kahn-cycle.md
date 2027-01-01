---
layout: single
lang: en
locale: en-US
title: "Topological sort and cyclic-dependency detection with Kahn's algorithm"
excerpt: "Implement indegree-based ordering for DAGs and validate build dependency constraints."
description: "Implement indegree-based ordering for DAGs and validate build dependency constraints."
permalink: /en/algorithm/topological-sort-kahn-cycle/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Build order is not alphabetical order

If A depends on B and B depends on C, the build order must be C→B→A. Represent prerequisite tasks as vertices with a directed edge from each prerequisite to its dependent task. A topological order places u before v for every edge u→v. It exists only in a directed acyclic graph (DAG), and need not be unique.

## 1. Kahn's algorithm

Compute each vertex's indegree. Enqueue all indegree-zero vertices, then repeatedly dequeue a vertex, remove its outgoing edges, and enqueue any newly zero-indegree vertices.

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

This example assumes vertex IDs are integers from 0 to n−1. Parallel edges are counted and removed consistently in both indegrees and adjacency lists. Validate IDs and duplicate-edge policy at input boundaries.

## 2. Example and counterexample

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

In the first graph, either 0 or 1 may come first. Verify the relative order of each edge rather than comparing to one arbitrary expected list.

## 3. Why does a graph with a cycle get stuck?

Every vertex on a cycle retains at least one prerequisite edge from the cycle. The algorithm only removes vertices with no remaining prerequisite. Thus a nonempty remainder when the queue empties implies a cycle. Conversely, every nonempty subgraph of a DAG must have a zero-indegree vertex: otherwise, repeatedly following incoming edges revisits a vertex.

Unprocessed vertices are not necessarily all cyclic; some depend on cycles. Use strongly connected components or a DFS-based cycle-recovery routine to identify the exact members.

## 4. Complexity and applications

Each vertex enters the queue once and each edge is handled once. Time and space O(V+E). If deterministic minimum vertex ID is required, a min-heap instead of deque gives O(E+V log V).

Use cases: dependency builds, ETL stages (load→transform→analyze), and project tasks. A parallel scheduler can run independent zero-indegree tasks concurrently. Shared resources, failure handling and concurrency limits require separate scheduling design.

## References

- [Python graphlib TopologicalSorter](https://docs.python.org/3/library/graphlib.html)
- [Kahn, Topological sorting of large networks (1962)](https://doi.org/10.1145/368996.369025)
