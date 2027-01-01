---
layout: single
lang: en
locale: en-US
title: "Binary lifting for lowest common ancestor queries: preprocessing, proof and tests"
excerpt: "Build ancestor tables, align depths, prove query invariants, test a Python solution and evaluate memory costs."
description: "Build ancestor tables, align depths, prove query invariants, test a Python solution and evaluate memory costs."
permalink: /en/algorithm/binary-lifting-lowest-common-ancestor/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 13:08:24 +0900
last_modified_at: 2027-01-01 13:08:24 +0900
---

## What if we repeatedly need the common supervisor of two nodes?

In a rooted tree, the lowest common ancestor (LCA) is the deepest node that is an ancestor of both query nodes. It is useful for directory hierarchy relationships, organizational trees, and calculations of the length of a tree path.

Walking one parent pointer at a time is simple, but on a chain the worst case is O(n) per query. When the tree is fixed and queried repeatedly, preprocessing can reduce each query to O(log n).

## 1. Store ancestors at powers of two

Define up[j][v] as the ancestor of v that is 2^j edges above it, and make the root its own parent.

```text
up[0][v] = parent[v]
up[j][v] = up[j-1][ up[j-1][v] ]
```

For a node at depth 13, use 13=8+4+1 to move up to depth zero: three table lookups instead of thirteen steps. The maximum depth is n-1, so n.bit_length() table rows suffice for every possible depth difference.

## 2. Two query stages and their invariant

First move the deeper node up to the other's depth. If the nodes coincide, that node is the LCA. Otherwise inspect jumps from largest to smallest and move both nodes upward only when their candidate ancestors differ.

At equal depth, if equal-length jumps lead to different nodes, both are still below their common ancestor. If the candidates coincide, that jump may overshoot the desired pair, so skip it. After processing every jump size, the two distinct nodes have the same parent, which is their deepest common ancestor.

## 3. Python implementation and edge cases

```python
from collections import deque

class LCA:
    def __init__(self, n, edges, root=0):
        if n <= 0 or not 0 <= root < n or len(edges) != n - 1:
            raise ValueError("expected a nonempty tree")
        adj = [[] for _ in range(n)]
        for u, v in edges:
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError("invalid vertex")
            adj[u].append(v)
            adj[v].append(u)

        self.depth = [-1] * n
        parent = [root] * n
        self.depth[root] = 0
        q = deque([root])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if self.depth[v] == -1:
                    parent[v] = u
                    self.depth[v] = self.depth[u] + 1
                    q.append(v)
        if -1 in self.depth:
            raise ValueError("tree must be connected")

        self.up = [parent]
        for _ in range(1, n.bit_length()):
            prev = self.up[-1]
            self.up.append([prev[prev[v]] for v in range(n)])

    def query(self, a, b):
        n = len(self.depth)
        if not (0 <= a < n and 0 <= b < n):
            raise ValueError("invalid vertex")
        if self.depth[a] < self.depth[b]:
            a, b = b, a
        diff = self.depth[a] - self.depth[b]
        for j, row in enumerate(self.up):
            if diff & (1 << j):
                a = row[a]
        if a == b:
            return a
        for row in reversed(self.up):
            if row[a] != row[b]:
                a, b = row[a], row[b]
        return self.up[0][a]

tree = LCA(7, [(0,1),(0,2),(1,3),(1,4),(2,5),(5,6)])
assert tree.query(3, 4) == 1
assert tree.query(3, 6) == 0
assert tree.query(5, 6) == 5
assert tree.query(2, 2) == 2
print("all tests passed")
```

The code builds depths and parents using BFS. Checking n-1 edges and connectivity validates the undirected tree assumption. It avoids recursive DFS and therefore does not hit Python's recursion limit on long chains. Tests cover siblings, nodes sharing only the root, parent-child pairs and identical nodes.

## 4. Costs and when preprocessing pays off

| Method | Preprocessing | Worst-case query | Memory |
|---|---:|---:|---:|
| Walk parent pointers | O(n) | O(n) | O(n) |
| Binary lifting | O(n log n) | O(log n) | O(n log n) |

At n=100,000, the table has 17 rows. With packed 32-bit integers the table alone takes around 6.8 MB; Python lists incur further object and reference costs. Under tight memory constraints, use suitable packed arrays, choose another language or select a different algorithm based on query volume.

For unweighted edges, distance(a,b)=d(a)+d(b)-2d(LCA(a,b)). In the example, nodes 3 and 6 have depths 2 and 3 and share the root at depth zero, giving distance 5.

## 5. Failure modes and practical validation

The table assumes a fixed rooted tree. Adding or removing edges or changing the root without rebuilding the table may yield incorrect results. The same definition cannot simply be transferred to DAGs or arbitrary graphs. Evaluate update costs and alternative data structures for dynamic trees.

Before deployment, generate several small random trees and compare every node pair to a simple parent-pointer implementation. Then test chains, stars and balanced trees, measuring preprocessing duration, median query time and memory separately. If preprocessing costs more than the total query time saved, choose the simpler method.

## Further reading

- [Carnegie Mellon University: LCA tutorial](https://www.contest.cs.cmu.edu/295/s20/tutorials/lca.mark)
- [Related guide: interval scheduling](/en/algorithm/interval-scheduling-earliest-finish/)
