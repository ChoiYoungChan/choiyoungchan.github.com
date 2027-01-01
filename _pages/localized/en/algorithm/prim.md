---
layout: single
lang: en
locale: en-US
title: "Prim's algorithm: minimum spanning tree with a heap or matrix (C++)"
excerpt: "Expand a connected tree by the lightest crossing edge; compare correct heap and dense matrix implementations."
description: "Expand a connected tree by the lightest crossing edge; compare correct heap and dense matrix implementations."
permalink: /en/algorithm/prim/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-15
last_modified_at: 2027-01-01
---

## What is Prim's algorithm?
Prim's algorithm finds an MST in a connected, weighted, undirected graph. Like Kruskal it is greedy, but it starts from one vertex and grows a single connected tree.

![Prim tree-expansion illustration](https://github.com/user-attachments/assets/40ffc2a1-23e2-4609-afdf-35b8113ce266)
Source: [University of Wisconsin computer science page](https://pages.cs.wisc.edu/~daeyeon/).

## How it works
1. Choose any starting vertex.
2. Add its outgoing edges to a min-priority queue (or maintain cheapest connection keys).
3. Pop the least-weight candidate. If its destination is already in the tree, discard it.
4. Otherwise accept its actual source/destination edge, add the destination, and enqueue outgoing edges to vertices not yet in the tree.
5. Stop when all vertices are reached. If no candidate remains first, the graph is disconnected.

The cut property justifies choosing a minimum-weight edge crossing from the current tree to outside. The tree remains connected and acyclic, since each accepted edge adds one new vertex. Different starting points or equal edge weights can produce different MSTs of the same total cost.

## Example 1: adjacency list and minimum heap (C++)

~~~cpp
#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

struct Edge { int to, weight; };
int main() {
    const int n = 5;
    std::vector<std::vector<Edge>> adj(n);
    auto add = [&](int u, int v, int w) {
        adj[u].push_back({v,w}); adj[v].push_back({u,w});
    };
    add(0,1,2); add(0,3,6); add(1,2,3); add(1,3,8);
    add(1,4,5); add(2,4,7); add(3,4,9);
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

The result uses edges 0–1(2), 1–2(3), 1–4(5), 0–3(6), weight 16. Store the source vertex in the heap rather than reconstructing a parent by scanning all adjacent edges (which can print an incorrect edge).

Lazy insertion of crossing edges uses O(E log E) time and O(E) heap space in the worst case; indexed decrease-key heaps can instead achieve O(E log V).

## Example 2: adjacency matrix and arrays (C++)

~~~cpp
#include <iostream>
#include <limits>
#include <vector>

int main() {
    const int n = 5, INF = std::numeric_limits<int>::max();
    std::vector<std::vector<int>> adj(n, std::vector<int>(n, INF));
    auto add = [&](int u, int v, int w) {
        adj[u][v] = adj[v][u] = w;
    };
    add(0,1,2); add(0,3,6); add(1,2,3); add(1,3,8);
    add(1,4,5); add(2,4,7); add(3,4,9);
    std::vector<int> key(n, INF), parent(n, -1);
    std::vector<bool> inTree(n, false);
    key[0] = 0;
    long long total = 0;
    for (int i = 0; i < n; ++i) {
        int u = -1;
        for (int v = 0; v < n; ++v)
            if (!inTree[v] && (u == -1 || key[v] < key[u])) u = v;
        if (u == -1 || key[u] == INF) {
            std::cout << "Disconnected graph\n"; return 1;
        }
        inTree[u] = true; total += key[u];
        if (parent[u] != -1)
            std::cout << parent[u] << " - " << u << ": " << key[u] << '\n';
        for (int v = 0; v < n; ++v)
            if (!inTree[v] && adj[u][v] < key[v]) {
                key[v] = adj[u][v]; parent[v] = u;
            }
    }
    std::cout << "Total " << total << '\n';
}
~~~

The matrix version explicitly stores each vertex's cheapest parent and iterates V times including the start vertex; the accepted V−1 edges again sum to 16. Complexity O(V²), matrix memory O(V²). The INF sentinel represents absent edges, so don't use that exact sentinel as a real weight.

## Advantages and trade-offs
Prim always produces one connected partial tree, making the progress easy to inspect. The matrix variant works well when a graph is dense; sorting every edge in Kruskal may then be more costly. On sparse graphs, heap Prim and DSU-based Kruskal both work well and input representation matters. A matrix can be wasteful for sparse data. A disconnected graph needs separate component runs or an explicit no-MST result.

[Compare Kruskal](/algorithm/kruskal/) and [spanning trees](/algorithm/spanning-tree/).
