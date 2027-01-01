---
layout: single
lang: en
locale: en-US
title: "Kruskal's algorithm: minimum spanning trees with Union-Find (C++)"
excerpt: "Sort edges and use path compression and union by rank to construct a minimum spanning tree."
description: "Sort edges and use path compression and union by rank to construct a minimum spanning tree."
permalink: /en/algorithm/kruskal/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-15
last_modified_at: 2027-01-01
---

## What is Kruskal's algorithm?
Kruskal constructs a minimum spanning tree (MST) of a connected, weighted, undirected graph. It is greedy: take the least-weight edge that does not form a cycle. The goal is to connect every vertex with V−1 edges while minimizing total weight, not to minimize distances between individual vertices.

![Kruskal edge-selection illustration](https://github.com/user-attachments/assets/8223da35-bfb8-4efe-8a6e-14221614a991)
Source: [C Data Structures, O'Reilly](https://www.oreilly.com/library/view/c-data-structures/9781788833738/a2714e77-af8c-494a-a485-df5521ced3f0.xhtml).

## Steps and correctness
1. Sort all edges by ascending weight.
2. Initially each vertex is its own disjoint set.
3. For each edge (u,v), test whether its endpoints belong to different sets. If so, add it to the result and union their sets.
4. Finish after V−1 accepted edges or exhausting the input.

The chosen edges are a forest at every stage. By the cut property, a minimum-weight edge crossing a cut that respects the forest can safely be added to some MST. Union-Find detects cycles without traversing the whole forest. Path compression and union by rank give near-constant amortized operations (inverse Ackermann complexity).

## C++ example
The source example uses C++ rather than C#. This version also uses union by rank, stops once complete and explicitly detects disconnected input.

~~~cpp
#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>

struct Edge { int u, v, weight; };
class DSU {
    std::vector<int> parent, rank;
public:
    explicit DSU(int n) : parent(n), rank(n, 0) {
        std::iota(parent.begin(), parent.end(), 0);
    }
    int find(int x) {
        return parent[x] == x ? x : parent[x] = find(parent[x]);
    }
    bool unite(int a, int b) {
        a = find(a); b = find(b);
        if (a == b) return false;
        if (rank[a] < rank[b]) std::swap(a, b);
        parent[b] = a;
        if (rank[a] == rank[b]) ++rank[a];
        return true;
    }
};
int main() {
    int n = 4;
    std::vector<Edge> edges = {
        {0,1,10}, {0,2,6}, {0,3,5}, {1,3,15}, {2,3,4}
    };
    std::sort(edges.begin(), edges.end(), [](const Edge& a, const Edge& b) {
        return a.weight < b.weight;
    });
    DSU dsu(n);
    std::vector<Edge> mst;
    long long total = 0;
    for (const auto& e : edges) {
        if (dsu.unite(e.u, e.v)) {
            mst.push_back(e); total += e.weight;
            if (mst.size() == static_cast<std::size_t>(n - 1)) break;
        }
    }
    if (mst.size() != static_cast<std::size_t>(n - 1)) {
        std::cout << "Disconnected graph\n";
        return 1;
    }
    for (const auto& e : mst)
        std::cout << e.u << " - " << e.v << ": " << e.weight << '\n';
    std::cout << "Total " << total << '\n';
}
~~~

The accepted edges are 2–3 (4), 0–3 (5) and 0–1 (10), totaling 19. If a graph is disconnected, the algorithm finds a minimum spanning forest instead; it cannot produce one spanning tree.

## Complexity and comparison
Sorting takes O(E log E); DSU work is O(E α(V)), giving O(E log E) time overall and O(V) DSU memory plus edges. Sparse edge-list graphs suit Kruskal well. Heap-based Prim is often useful for adjacency lists, while the matrix implementation of Prim runs in O(V²), making it attractive for dense graphs. Neither necessarily finds a better weight: both are correct MST algorithms, although equal weights may yield different MSTs.

Kruskal is straightforward and supports forest construction, but must access and sort all edges, and its intermediate result can contain multiple components rather than a single connected tree. Choose the representation and complexity fitting the actual input.

[Prim's algorithm](/algorithm/prim/) and [spanning trees](/algorithm/spanning-tree/).
