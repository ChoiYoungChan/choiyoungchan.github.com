---
layout: single
lang: en
locale: en-US
title: "Dijkstra shortest paths in C++: priority queue versus adjacency matrix"
excerpt: "Find shortest paths from one source on nonnegative weighted graphs, compare sparse and dense implementations and handle unreachable vertices."
description: "Find shortest paths from one source on nonnegative weighted graphs, compare sparse and dense implementations and handle unreachable vertices."
permalink: /en/algorithm/dijkstra/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-10-27
last_modified_at: 2027-01-01 22:40:00 +0900
---

## Dijkstra's algorithm

Dijkstra computes shortest distances from one source to every reachable vertex in a graph with nonnegative edge weights. In each step it greedily chooses the smallest tentative distance and relaxes outgoing edges. When a vertex with minimum distance is removed, no later path can make that distance smaller, provided all edge weights are nonnegative.

![Dijkstra shortest-path illustration](https://github.com/user-attachments/assets/026ecebc-eec7-4da8-82df-84387e26dc03)

[Original illustration source](https://www.geeksforgeeks.org/dijkstras-shortest-path-algorithm-greedy-algo-7/).

Initialize the source to zero and other distances to infinity. Pop the nearest candidate, skip stale queue entries, and update each neighbor if d[u]+w(u,v) is smaller. Stop when the queue is empty; unreachable vertices remain infinite.

## Heap and matrix versions

| Approach | Time | Storage |
| --- | --- | --- |
| Adjacency list and heap | O((V+E) log V) with standard simple-graph assumptions | O(V+E) |
| Adjacency matrix | O(V²) | O(V²) |
| Bellman-Ford | O(VE) | Depends on graph representation |

Bellman-Ford supports negative edges and can detect negative cycles reachable from the source; Dijkstra cannot generally solve negative-weight graphs. Multiple equal-cost shortest paths may exist; Dijkstra still guarantees a minimum cost, not a unique path. Store a predecessor on each improvement to reconstruct a route.

## C++17 example

The following combines the original two representations with 64-bit distances and unreachable-vertex checks. It assumes nonnegative, representable edge weights.

{% raw %}
```cpp
#include <functional>
#include <iostream>
#include <limits>
#include <queue>
#include <utility>
#include <vector>
using namespace std;
using Cost = long long;
const Cost INF = numeric_limits<Cost>::max()/4;
struct Edge { int to; Cost weight; };

vector<Cost> heapDijkstra(const vector<vector<Edge>>& adj, int s) {
    vector<Cost> d(adj.size(), INF);
    priority_queue<pair<Cost,int>, vector<pair<Cost,int>>, greater<pair<Cost,int>>> q;
    d[s]=0; q.push({0,s});
    while(!q.empty()) {
        auto [cost,u]=q.top(); q.pop();
        if(cost!=d[u]) continue;
        for(auto [v,w]:adj[u]) {
            if(w <= INF-cost && cost+w<d[v]) {
                d[v]=cost+w; q.push({d[v],v});
            }
        }
    }
    return d;
}
vector<Cost> matrixDijkstra(const vector<vector<Cost>>& m, int s) {
    int n=m.size();
    vector<Cost> d(n,INF);
    vector<bool> done(n,false);
    d[s]=0;
    for(int step=0;step<n;++step) {
        int u=-1;
        for(int v=0;v<n;++v)
            if(!done[v] && d[v]<INF && (u==-1 || d[v]<d[u])) u=v;
        if(u==-1) break;
        done[u]=true;
        for(int v=0;v<n;++v)
            if(!done[v] && m[u][v]<INF && m[u][v]<=INF-d[u])
                d[v]=min(d[v],d[u]+m[u][v]);
    }
    return d;
}
int main(){
    vector<vector<Edge>> adj(6);
    adj[0]={{1,4},{2,2}}; adj[1]={{2,1},{3,5}};
    adj[2]={{3,8},{4,10}}; adj[3]={{4,2},{5,6}};
    adj[4]={{5,3}};
    vector<vector<Cost>> matrix(6,vector<Cost>(6,INF));
    for(int u=0;u<6;++u) for(auto e:adj[u]) matrix[u][e.to]=e.weight;
    auto d=heapDijkstra(adj,0);
    auto check=matrixDijkstra(matrix,0);
    for(auto x:d) cout<<x<<" ";
    cout<<"\nmatch="<<boolalpha<<(d==check)<<"\n";
}
```
{% endraw %}

Expected distances are 0, 4, 2, 9, 11, 14, and match=true. This uses the original directed graph. Real route planning must encode relevant costs such as time and road constraints in the graph, rather than assuming distance alone represents every objective.

Dijkstra is used in network routing, navigation and game pathfinding. For unweighted graphs, BFS is simpler. For a single known destination with a useful heuristic, A* can reduce exploration.
