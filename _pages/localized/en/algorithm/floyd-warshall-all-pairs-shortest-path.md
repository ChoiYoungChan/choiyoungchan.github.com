---
layout: single
lang: en
locale: en-US
title: "Floyd-Warshall: all-pairs shortest paths and the effects of negative cycles"
excerpt: "Derive the dynamic programming recurrence, examine O(V³) complexity and handle negative cycles."
description: "Derive the dynamic programming recurrence, examine O(V³) complexity and handle negative cycles."
permalink: /en/algorithm/floyd-warshall-all-pairs-shortest-path/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:41:31 +0900
last_modified_at: 2027-01-01
---

## What if every source-destination pair needs a distance?

For a network with relatively few vertices and many edges, we may want fast queries of the shortest distance between any pair. Floyd-Warshall computes all pairs, permitting negative edges while handling negative cycles separately.

## 1. Dynamic programming recurrence

Let D^(k)[i][j] be the minimum cost from i to j when only vertices 0 through k may occur as intermediate vertices.

```text
D^(k)[i][j] = min(D^(k-1)[i][j],
                  D^(k-1)[i][k] + D^(k-1)[k][j])
```

An optimum either avoids k or can be split into i→k and k→j. In the absence of negative cycles, repeated vertices can be removed without increasing path cost.

## 2. Implementation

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

    # Pairs reachable through a negative cycle have no finite shortest path.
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

Parallel edges initialize to their minimum weight. Keep k as the outer loop: k determines the permitted intermediate set, while changing arbitrary loop order can break the dynamic programming invariant. Unreachable pairs remain positive infinity; the test cases expect a cheaper two-edge path, an unreachable return, and appropriate negative infinity for an affected pair.

## 3. Negative cycles

A negative diagonal d[k][k] means a negative closed walk at k exists. The code marks d[i][j] as negative infinity when i reaches such a vertex and j is reachable from it. Not every pair is affected by a cycle. Unreachable pairs and disconnected components retain their independent results. The affected pairs are collected before rewriting distances to avoid mixing reachability and cycle marking.

## 4. Complexity and alternatives

Core time O(V³), matrix storage O(V²). The affected-pair pass is also O(V³) worst-case and the affected list O(V²). For larger sparse graphs, repeated Dijkstra is suitable with nonnegative weights or Johnson's algorithm with negative edges but no negative cycles. Store next-hop or predecessor information for path reconstruction; negative-infinity pairs have no finite path to reconstruct.

## 5. Verification

Run Bellman-Ford from each source and compare each row on small graphs without negative cycles. Include disconnected nodes, parallel edges, weight zero, negative self-loops and components unaffected by a cycle.

## References

- [Floyd, Algorithm 97: Shortest Path (1962)](https://doi.org/10.1145/367766.368168)
- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
