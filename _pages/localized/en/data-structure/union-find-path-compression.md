---
layout: single
lang: en
locale: en-US
title: "Union-Find and path compression: dynamic connectivity with DSU"
excerpt: "Implement union by size and path halving, analyze amortized complexity and detect undirected cycles."
description: "Implement union by size and path halving, analyze amortized complexity and detect undirected cycles."
permalink: /en/data-structure/union-find-path-compression/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Avoid traversing the entire graph for each new edge
When network edges are incrementally added and connectivity queried repeatedly, BFS on every query is costly. Disjoint Set Union (DSU), or Union-Find, efficiently maintains partitions that only merge. Every vertex belongs to a rooted parent tree. find returns its representative and union merges representatives.

## 1. Python implementation
```python
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, x):
        if not 0 <= x < len(self.parent):
            raise IndexError(x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)

d = DSU(5)
assert d.union(0, 1)
assert d.union(1, 2)
assert d.connected(0, 2)
assert not d.connected(0, 3)
assert not d.union(2, 0)
assert d.components == 3
```
Path halving replaces a vertex's parent with its grandparent during find. Union by size attaches the smaller tree to the larger, restricting growth in depth.

## 2. Complexity
With size-based union alone, a node's tree size at least doubles whenever its depth increases, so depth is O(log n). Combined with efficient path compression techniques the amortized operation cost is O(α(n)), where α is the inverse Ackermann function and grows extremely slowly. This is a bound over a sequence, not a claim that every operation is worst-case O(1). Two arrays require O(n) space.

## 3. Undirected cycles and MST
When a new undirected edge joins vertices already in the same component, it creates a cycle and union returns False. Kruskal's minimum spanning tree algorithm processes edges by increasing weight and chooses only successful unions. DSU does not generally detect directed cycles in this manner, nor does it support splitting a merged component or arbitrary online edge deletion; these require alternative structures or offline dynamic connectivity.

## 4. Verification
Check isolated roots, repeated union without decreasing component count, and compare random connectivity queries with BFS after additions. Measure parent-path length before and after repeated find to observe compression. Do not use representative numbers as permanent external IDs; roots may change with union order. Reject invalid indices and define whether a zero-vertex structure is permitted; these cases belong to the public API contract.

## References

- [Tarjan, Efficiency of a Good But Not Linear Set Union Algorithm (1975)](https://doi.org/10.1145/321879.321884)
- [Princeton Algorithms: Union-Find](https://algs4.cs.princeton.edu/15uf/)
