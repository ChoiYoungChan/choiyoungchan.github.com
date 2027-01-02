---
layout: single
lang: en
locale: en-US
title: "Kosaraju SCC: find cyclic dependency groups and build a condensation DAG"
excerpt: "Compute strongly connected components with two graph passes and construct an acyclic condensation graph."
description: "Compute strongly connected components with two graph passes and construct an acyclic condensation graph."
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /en/algorithm/kosaraju-scc-condensation-dag/
---

If module A depends on B and B depends on A, they form a mutually reachable group. Topological sorting can detect a cycle but does not identify each maximal mutually reachable set. Strongly connected components (SCCs) provide that partition.

![Compute strongly connected components with two graph passes and construct an acyclic condensation graph.](/assets/images/coding/2027-01-02-kosaraju-scc-condensation-dag-en.svg)

## 1. Finish times and the transpose graph

Run DFS on directed graph G and append vertices when their exploration finishes. Build Gᵀ by reversing every edge. Traverse Gᵀ in decreasing finish-time order, skipping already assigned vertices. Each traversal yields one SCC.

Why does this work? Contracting each SCC yields a directed acyclic graph: a cycle of components would make them mutually reachable and therefore one SCC. For a condensation edge C→D, max finish(C)>max finish(D) in the first DFS. If C is visited first, exploration reaches and finishes D before C. If D is visited first, it cannot reach C and thus finishes before C. Consequently, the unassigned SCC with the largest finish time has no incoming edge from another unassigned SCC. In the transpose it cannot escape to any other unassigned component, so the second pass finds precisely that SCC.

## 2. Iterative DFS implementation

Run with Python 3. To avoid recursion limits, use a stack of (vertex, neighbor iterator) pairs to preserve true exit order. Recording discovery order instead of finish order is a common error.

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

**Expected output**

```text
[[0, 1], [2, 3, 4], [5]] [(0, 1), (1, 2)]
```

## 3. Complexity and condensation edges

The graph passes take O(V+E) time and require O(V+E) space for adjacency lists and traversal state. The example sorts each component for readable output, adding up to O(V log V) time; remove that sort when it is unnecessary.

A condensation edge connects different component IDs along an edge of the original graph. A set deduplicates parallel component edges. Topologically sort the resulting DAG to schedule cyclic dependency groups as units. Component IDs depend on traversal order and should not be treated as persistent group identities.

## 4. Tests and applications

- A graph without edges has one SCC per vertex.
- A directed chain has singleton SCCs; a directed cycle groups all its vertices.
- Self loops and duplicate edges do not change the partition.
- Include disconnected and empty graphs; assert every vertex is assigned exactly once.

Applications include module dependency analysis, cycle groups in build graphs, and identifying possible deadlock groups. Mutual reachability alone does not prove an actual deadlock in every system.

## References

- [Algorithm / Strongly Connected Components](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.kosaraju_strongly_connected_components.html)
