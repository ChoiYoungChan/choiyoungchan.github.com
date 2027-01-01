---
layout: single
lang: en
locale: en-US
title: "Breadth-first search (BFS) in C++: queues and unweighted shortest paths"
excerpt: "Explore a graph by distance layers using a queue; record distances and prevent duplicate scheduling."
description: "Explore a graph by distance layers using a queue; record distances and prevent duplicate scheduling."
permalink: /en/algorithm/bfs/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-10-25
last_modified_at: 2027-01-01 22:40:00 +0900
---

## Breadth-first search

BFS explores the graph in layers: first the source, then its adjacent vertices, then all vertices one level farther away. It uses a first-in, first-out queue and marks vertices when enqueuing, not when removing them. This avoids adding the same vertex several times.

![BFS exploration layers](https://github.com/user-attachments/assets/cfc09de8-18b9-422d-b577-e6781f8fefe7)

[Original diagram source, University of Illinois CS 225](https://courses.grainger.illinois.edu/cs225/sp2022/resources/bfs-dfs/).

In an unweighted graph or one where all edge costs are equal and positive, first discovery yields the shortest distance by edge count. Dijkstra handles general nonnegative weights. BFS and DFS both explore reachable vertices in O(V+E) time with adjacency lists; BFS can consume significant queue storage on wide graphs.

## C++ example

The original heading referred to C#, but the original implementation was C++. This version preserves its directed example graph, adds distances and records predecessors.

{% raw %}
```cpp
#include <iostream>
#include <queue>
#include <vector>
using namespace std;
int main(){
    vector<vector<int>> adj{{1,2},{3,4},{4},{5},{5},{}};
    vector<int> distance(adj.size(),-1), parent(adj.size(),-1);
    queue<int> q;
    distance[0]=0; q.push(0);
    while(!q.empty()){
        int u=q.front(); q.pop();
        cout<<u<<" ";
        for(int v:adj[u]){
            if(distance[v]!=-1) continue;
            distance[v]=distance[u]+1; parent[v]=u; q.push(v);
        }
    }
    cout<<"\nDistance to 5: "<<distance[5]<<"\n";
}
```
{% endraw %}

Expected visitation order: 0 1 2 3 4 5, distance to 5: 3. For undirected graphs, add reverse edges. To reconstruct a path, follow predecessors from the destination to the source and reverse them.

BFS is useful in unweighted maps, degrees of separation and network reachability. It does not explore disconnected components unless restarted from unvisited vertices. Compare DFS when the goal is cycle detection or depth-based traversal, not shortest path.
