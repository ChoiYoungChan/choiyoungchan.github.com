---
layout: single
lang: ja
locale: ja-JP
title: "C++の幅優先探索（BFS）：キューと無重み最短経路"
excerpt: "キューで距離の層ごとに探索し、距離の記録と重複登録防止を実装する。"
description: "キューで距離の層ごとに探索し、距離の記録と重複登録防止を実装する。"
permalink: /ja/algorithm/bfs/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-10-25
last_modified_at: 2027-01-01 22:40:00 +0900
---

## 幅優先探索とは

BFSは始点からの距離の層ごとに探索します。始点、その隣接頂点、さらに1層離れた頂点の順に広がります。FIFOキューを使用し、頂点の取り出し時ではなく登録時に訪問済みとして扱うと、重複登録を防げます。

![BFSが距離の層ごとに広がる図](https://github.com/user-attachments/assets/cfc09de8-18b9-422d-b577-e6781f8fefe7)

[元の図の出典：University of Illinois CS 225](https://courses.grainger.illinois.edu/cs225/sp2022/resources/bfs-dfs/)。

無重み、またはすべての辺が等しい正のコストなら、最初に発見した経路が辺数で最短です。一般の非負重みにはダイクストラ法を使います。隣接リストではBFSとDFSはいずれもO(V+E)ですが、幅の広いグラフではキューのメモリ消費が増えます。

## C++実装例

元の見出しではC#と記載されていましたが、実際の原文コードはC++です。有向グラフを維持し、距離と直前の頂点を記録するようにしました。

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

期待訪問順序は0 1 2 3 4 5、頂点5までの距離は3です。無向グラフなら逆方向の辺も追加します。経路の復元は目標から親をたどり、逆順に並べます。

BFSは無重みマップ、知人関係の距離、ネットワーク到達性の探索に役立ちます。非連結成分も探索するには未訪問頂点から再開します。閉路検出や深さ方向の探索が目的ならDFSを検討します。
