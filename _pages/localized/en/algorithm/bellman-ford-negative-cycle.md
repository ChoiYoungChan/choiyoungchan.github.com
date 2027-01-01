---
layout: single
lang: en
locale: en-US
title: "Bellman-Ford: shortest paths with negative edges and negative-cycle detection"
excerpt: "Understand edge relaxation and the path-length invariant through Python examples."
description: "Understand edge relaxation and the path-length invariant through Python examples."
permalink: /en/algorithm/bellman-ford-negative-cycle/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## When Dijkstra's algorithm is not enough

Suppose A→B costs 2, A→C costs 5, and C→B costs −10. A conventional Dijkstra algorithm finalizes B at cost 2 and misses the optimum A→C→B with cost −5. Bellman-Ford works with negative edges when no negative cycle is reachable from the source.

## 1. Edge relaxation

For an edge u→v of weight w, update dist[v] = min(dist[v], dist[u] + w). Initialize only the source distance to zero, everything else to infinity. Each complete round considers at least every path with at most that round's edge count. A shortest simple path in a graph without reachable negative cycles uses at most V−1 edges, so V−1 rounds suffice.

## 2. Implementation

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

# The weights of cycle 1→2→1 sum to −1.
assert bellman_ford(3, [(0, 1, 1), (1, 2, 2), (2, 1, -3)], 0)[1]
# A negative cycle unreachable from the source is not reported.
assert not bellman_ford(3, [(1, 2, -2), (2, 1, 1)], 0)[1]
```

The assertions distinguish a negative edge, a reachable negative cycle with total weight −1, and an unreachable cycle. This function reports whether a reachable negative cycle exists, but does not classify individual affected nodes. When a negative cycle is detected, do not treat all returned distances as valid shortest paths.

## 3. What a negative cycle means

Each repetition of a negative-weight cycle makes the path cost smaller. If the source reaches the cycle and the destination is reachable from it, there is no finite minimum cost. After V−1 rounds, start a graph traversal at endpoints of relaxable edges to mark downstream affected vertices as negative infinity. To detect a cycle anywhere in the graph, use a virtual super-source with zero-cost edges to every vertex.

## 4. Complexity and selection

- Time O(VE): up to V−1 edge passes.
- O(V) distance storage and O(E) input edge storage.
- Early termination after a pass with no update.
- With nonnegative weights, heap-based Dijkstra is generally preferable.
- For a DAG, topological order supports shortest paths even with negative edges in O(V+E).

## 5. Verification

Compare results on small random graphs against Floyd-Warshall, using only finite comparisons when negative cycles are absent. Include disconnected vertices, parallel edges, zero weights and negative self-loops. Python integers have arbitrary precision; fixed-width arithmetic in other languages requires bounds checks before adding an INF sentinel or large weight.

## References

- [MIT OpenCourseWare 6.006: Bellman-Ford](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/resources/lecture-17-bellman-ford/)
- [Bellman, On a routing problem (1958)](https://doi.org/10.1090/qam/102435)
