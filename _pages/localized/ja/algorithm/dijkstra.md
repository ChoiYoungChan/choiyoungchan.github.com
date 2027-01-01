---
layout: single
lang: ja
locale: ja-JP
title: "C++のダイクストラ法：優先度付きキューと隣接行列による最短経路"
excerpt: "非負重みグラフの単一始点最短経路を、疎グラフと密グラフの実装・到達不能頂点への対応を比較して学ぶ。"
description: "非負重みグラフの単一始点最短経路を、疎グラフと密グラフの実装・到達不能頂点への対応を比較して学ぶ。"
permalink: /ja/algorithm/dijkstra/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-10-27
last_modified_at: 2027-01-01 22:40:00 +0900
---

## ダイクストラ法とは

ダイクストラ法は非負の重みを持つグラフで、単一の始点から到達可能な各頂点への最短距離を計算します。最小の暫定距離を持つ頂点を貪欲に選び、その出辺を緩和します。全辺が非負なら、最小距離が確定した頂点への距離が後から短くなることはありません。

![ダイクストラ法による最短経路の模式図](https://github.com/user-attachments/assets/026ecebc-eec7-4da8-82df-84387e26dc03)

[元の図の出典](https://www.geeksforgeeks.org/dijkstras-shortest-path-algorithm-greedy-algo-7/)。

始点を0、他の距離を無限大に初期化します。最小候補を取得し、古いキュー項目は除外します。d[u]+w(u,v)が現在の距離より短ければ更新します。キューが空になれば終了し、到達不能な頂点は無限大のままです。

## ヒープと隣接行列の比較

| 実装 | 時間計算量 | メモリ |
| --- | --- | --- |
| 隣接リスト・ヒープ | O((V+E) log V)（一般的な単純グラフ） | O(V+E) |
| 隣接行列 | O(V²) | O(V²) |
| ベルマン・フォード | O(VE) | グラフ表現による |

負の辺がある場合はベルマン・フォードを使えます。始点から到達可能な負閉路も検出できますが、ダイクストラ法は一般の負重みには適用できません。同じ最小コストの経路が複数あっても、最小コスト自体は保証されます。経路を復元するには距離更新時に直前の頂点を記録します。

## C++17実装例

原文の二つの実装をまとめ、64ビット距離と到達不能頂点の確認を追加しました。入力辺は非負かつ表現可能な値と仮定します。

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

期待距離は0, 4, 2, 9, 11, 14で、match=trueです。原文の有向グラフを使っています。経路計画で所要時間や道路制約が重要なら、それらをグラフのコストとして適切にモデル化します。

通信経路選択、ナビゲーション、ゲームの経路探索などで利用されます。無重みならBFS、目標位置が明確で有効なヒューリスティックがあればA*も検討できます。
