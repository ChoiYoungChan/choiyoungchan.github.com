---
layout: single
lang: en
locale: en-US
title: "Spanning trees and minimum spanning trees: Kruskal vs Prim (C++)"
excerpt: "Compare spanning, minimum-weight and shortest-path trees; implement MST algorithms and evaluate complexity."
description: "Compare spanning, minimum-weight and shortest-path trees; implement MST algorithms and evaluate complexity."
permalink: /en/algorithm/spanning-tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-02-13
last_modified_at: 2027-01-01
---

## Spanning tree versus minimum spanning tree
A spanning tree of a connected undirected graph includes every vertex, is connected, and contains no cycles. With V vertices it has exactly V−1 edges. This minimizes the number of edges needed for connectivity, not necessarily their total cost.

A minimum spanning tree (MST) additionally minimizes the sum of edge weights. It exists for every connected weighted undirected graph and may not be unique.

![Graph and spanning-tree illustration](https://github.com/user-attachments/assets/9502cf15-6658-478c-b72b-d216d0f3cd9d)
Source: [Spanning tree, GeeksforGeeks](https://www.geeksforgeeks.org/spanning-tree/).

## 1. Kruskal
Sort edges by increasing weight and add only edges connecting different DSU components. Union by rank and path compression prevent cycles efficiently. The cut property guarantees optimality. Time O(E log E), dominated by sorting.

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
        {0,1,1}, {1,2,2}, {0,2,3}, {2,3,4}, {1,3,5}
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

For the example graph, the selected edges 0–1(1), 1–2(2), 2–3(4) produce weight 7. If fewer than V−1 edges can be selected, no spanning tree exists (a minimum spanning forest can still be returned). See the [Kruskal tutorial](/algorithm/kruskal/).

## 2. Prim
Start from a vertex and repeatedly add the lightest edge reaching an unvisited vertex. Maintaining the source in the priority queue makes the selected edges explicit.

~~~cpp
#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

struct Edge { int to, weight; };
int main() {
    const int n = 4;
    std::vector<std::vector<Edge>> adj(n);
    auto add = [&](int u, int v, int w) {
        adj[u].push_back({v,w}); adj[v].push_back({u,w});
    };
    add(0,1,1); add(1,2,2); add(0,2,3); add(2,3,4); add(1,3,5);
    using Candidate = std::tuple<int,int,int>; // weight, from, to
    std::priority_queue<Candidate, std::vector<Candidate>,
                        std::greater<Candidate>> pq;
    std::vector<bool> inTree(n, false);
    int taken = 0;
    long long total = 0;
    pq.push({0,-1,0});
    while (!pq.empty() && taken < n) {
        auto [w, from, u] = pq.top(); pq.pop();
        if (inTree[u]) continue;
        inTree[u] = true; ++taken; total += w;
        if (from != -1)
            std::cout << from << " - " << u << ": " << w << '\n';
        for (auto e : adj[u])
            if (!inTree[e.to]) pq.push({e.weight,u,e.to});
    }
    if (taken != n) {
        std::cout << "Disconnected graph\n"; return 1;
    }
    std::cout << "Total " << total << '\n';
}
~~~

Starting from vertex 0 also produces total 7. The heap-based lazy edge implementation costs O(E log E) and O(E) queue space worst-case; an indexed heap with decrease-key gives O(E log V). A matrix-based implementation can run in O(V²). See the [Prim tutorial](/algorithm/prim/).

## Comparison
![Kruskal and Prim comparison illustration](https://github.com/user-attachments/assets/58203b66-4740-4dbe-a633-8434fcea4969)

| Property | Kruskal | Prim |
| --- | --- | --- |
| Strategy | Sort all edges and merge components | Expand one connected tree |
| Typical structure | DSU plus edge list | Heap plus adjacency list, or matrix |
| Intermediate result | Forest | Connected partial tree |
| Dense graph | Sorting may be expensive | Matrix O(V²) can be effective |
| Disconnected graph | Naturally yields forest | Must start each component or report failure |

## Use cases, limitations and alternatives
MSTs are suitable for minimizing total cost of a connectivity backbone, such as cabling, network links or clustering. They eliminate cycles and redundant edges, which is good for low initial connection cost but bad for redundancy: losing one tree edge disconnects it. A connected input guarantees a spanning tree; dynamic insertion, deletion or weight changes generally require updating or recomputing the tree.

An MST does not minimize each vertex pair's travel cost. For example, edges AB=2, BC=2, AC=3: an MST picks AB and BC, while shortest A→C uses AC (3 instead of 4). Use Dijkstra for nonnegative single-source shortest paths or Floyd–Warshall for all-pairs paths when that is the actual goal. Plain DFS/BFS gives a spanning tree without optimizing edge costs.

Verify that all vertices are connected, exactly V−1 edges selected, no cycles formed, and total weight matches a small known fixture. Compare both independent algorithms on test graphs with ties, negative weights and disconnected components.
