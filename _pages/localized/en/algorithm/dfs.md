---
layout: single
lang: en
locale: en-US
title: "Depth-first search (DFS) in C++: recursion, reachability and graph structure"
excerpt: "Traverse a graph deeply, backtrack on exhausted branches, understand stack depth and compare alternatives to BFS."
description: "Traverse a graph deeply, backtrack on exhausted branches, understand stack depth and compare alternatives to BFS."
permalink: /en/algorithm/dfs/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-10-27
last_modified_at: 2027-01-01 22:40:00 +0900
---

## Depth-first search

DFS explores one branch as deeply as possible, then backtracks when all its neighbors are exhausted. A recursive call stack or an explicit stack stores the traversal state. Mark each vertex before visiting its neighbors so cycles do not recurse forever.

![DFS traversal going down one branch](https://github.com/user-attachments/assets/befe5052-959e-40f2-ab5b-e52c5c29a94b)

[Original diagram source, University of Illinois CS 225](https://courses.grainger.illinois.edu/cs225/sp2022/resources/bfs-dfs/).

DFS is useful for reachability, connected components, cycle detection, topological sorting of DAGs and backtracking. Cycle checks require more than a generic visited flag: a directed graph commonly uses white/gray/black states, while an undirected graph must account for the parent edge.

## C++ example

The original source implementation is C++, despite the C# headline. This revised example preserves its directed graph and separates the recursive traversal.

{% raw %}
```cpp
#include <iostream>
#include <vector>
using namespace std;
void visit(const vector<vector<int>>& adj, vector<bool>& seen, int u){
    seen[u]=true; cout<<u<<" ";
    for(int v:adj[u]) if(!seen[v])visit(adj,seen,v);
}
int main(){
    vector<vector<int>> adj{{1,2},{3,4},{4},{5},{5},{}};
    vector<bool> seen(adj.size(),false);
    visit(adj,seen,0);
    cout<<"\n";
}
```
{% endraw %}

Expected order: 0 1 3 5 4 2. Neighbor order determines the traversal order, which is not a shortest path guarantee.

With adjacency lists DFS runs in O(V+E) time and has O(V) visited storage. Recursive stack depth can be O(V), so for large/deep graphs use an explicit stack or a frame that stores the next neighbor index. BFS may instead hold many vertices in its queue if the graph is wide; neither universally uses less memory.

When finding every component, iterate through all vertices and start DFS whenever an unvisited one is encountered. For shortest paths in an unweighted graph use BFS; for routes with nonnegative weights use Dijkstra.
