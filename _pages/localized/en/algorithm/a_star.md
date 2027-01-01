---
layout: single
lang: en
locale: en-US
title: "A* pathfinding in C++: admissible heuristics and path reconstruction"
excerpt: "Combine known path cost and estimated remaining distance; implement grid search without raw pointers and explain optimality conditions."
description: "Combine known path cost and estimated remaining distance; implement grid search without raw pointers and explain optimality conditions."
permalink: /en/algorithm/a_star/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-11-05
last_modified_at: 2027-01-01 22:40:00 +0900
---

## How A* chooses which node to explore

A* prioritizes f(n)=g(n)+h(n), where g is the best known cost from the source and h estimates remaining cost to the goal. Unlike Dijkstra's search from the source alone, A* explores promising goal-directed candidates first.

![A* goal-directed exploration](https://github.com/user-attachments/assets/079d6a2e-4153-4b50-a908-2748f6d8179c)

[Original diagram source](https://en.wikipedia.org/wiki/A*_search_algorithm).

An admissible heuristic never exceeds the true remaining cost, and h(goal)=0. A consistent heuristic additionally satisfies h(a) ≤ cost(a,b)+h(b) for each edge. Under appropriate nonnegative costs, these properties support optimal searches; consistent h allows the usual closed-set rule. With inconsistent h, reopening nodes when their cost improves can be necessary.

| Movement model | Appropriate candidate |
| --- | --- |
| Four neighbors, unit cost | Manhattan: abs(dx)+abs(dy) |
| Euclidean distance costs | Euclidean: sqrt(dx²+dy²) |
| Eight neighbors, equal unit cost | Chebyshev: max(abs(dx),abs(dy)) |

Choose a lower bound that matches the movement model; Manhattan can overestimate when diagonal movements are allowed. A zero heuristic reduces A* to Dijkstra-style exploration.

## C++17 grid example

Start (0,0), goal (4,4), four-directional movement and unit edge cost. The original example used raw parent pointers; this version stores indices and skips stale priority-queue entries. To add walls, replace dots in the grid with #.

```cpp
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <queue>
#include <tuple>
#include <vector>
using namespace std;
int main() {
    const int W=5,H=5, INF=numeric_limits<int>::max();
    vector<string> grid{".....",".....",".....",".....","....."};
    const int start=0, goal=W*H-1;
    auto h=[&](int id){return abs(id%W-goal%W)+abs(id/W-goal/W);};
    vector<int> dist(W*H,INF),parent(W*H,-1);
    using State=tuple<int,int,int>; // f, cost, node
    priority_queue<State,vector<State>,greater<State>> open;
    dist[start]=0; open.push({h(start),0,start});
    const int dx[]={0,0,1,-1},dy[]={1,-1,0,0};
    while(!open.empty()){
        auto [f,g,u]=open.top(); open.pop();
        if(g!=dist[u]) continue;
        if(u==goal) break;
        for(int i=0;i<4;++i){
            int x=u%W+dx[i], y=u/W+dy[i];
            if(x<0||y<0||x>=W||y>=H||grid[y][x]=='#') continue;
            int v=y*W+x;
            if(g+1<dist[v]){
                dist[v]=g+1; parent[v]=u;
                open.push({dist[v]+h(v),dist[v],v});
            }
        }
    }
    if(dist[goal]==INF){cout<<"No path\n";return 0;}
    vector<int> path;
    for(int u=goal;u!=-1;u=parent[u])path.push_back(u);
    reverse(path.begin(),path.end());
    cout<<"Cost: "<<dist[goal]<<"\n";
    for(int u:path)cout<<"("<<u%W<<","<<u/W<<") ";
    cout<<"\n";
}
```

With the open grid, expected cost is 8; the exact route may vary with tie-breaking. Test an obstructed route and a completely blocked goal. The algorithm updates g and a parent whenever a cheaper route is found, then follows parents backward and reverses the result.

For a general weighted graph and Euclidean heuristic, store coordinates and calculate `std::hypot(x-xgoal,y-ygoal)` only when each edge's cost is at least its physical Euclidean length. Otherwise scale or replace the heuristic so it remains a lower bound. Runtime depends strongly on heuristic quality and the graph; worst-case exploration can still be large.
