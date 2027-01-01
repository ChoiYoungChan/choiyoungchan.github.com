---
layout: single
lang: ja
locale: ja-JP
title: "C++の深さ優先探索（DFS）：再帰・到達性・グラフ構造"
excerpt: "深い分岐を探索して戻るDFSを実装し、再帰スタックとBFSの違いを理解する。"
description: "深い分岐を探索して戻るDFSを実装し、再帰スタックとBFSの違いを理解する。"
permalink: /ja/algorithm/dfs/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-10-27
last_modified_at: 2027-01-01 22:40:00 +0900
---

## 深さ優先探索とは

DFSは一つの分岐をできるだけ深く探索し、隣接頂点をすべて処理したら前の分岐に戻ります。再帰の呼び出しスタック、または明示的なスタックで探索状態を保持します。閉路で無限再帰しないよう、隣接頂点を探索する前に訪問済みとして記録します。

![DFSが一つの分岐を深く探索する図](https://github.com/user-attachments/assets/befe5052-959e-40f2-ab5b-e52c5c29a94b)

[元の図の出典：University of Illinois CS 225](https://courses.grainger.illinois.edu/cs225/sp2022/resources/bfs-dfs/)。

到達性、連結成分、閉路検出、DAGのトポロジカルソート、バックトラッキングに有用です。ただし閉路検出には単なる訪問フラグでは不十分な場合があります。有向グラフでは未訪問・探索中・処理済みを区別し、無向グラフでは親に戻る辺を考慮します。

## C++実装例

元の見出しではC#と記載されていましたが、原文コードはC++です。有向グラフを維持し、再帰処理を独立させました。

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

期待順序は0 1 3 5 4 2です。隣接頂点の並び方によって探索順は変化し、最短経路は保証しません。

隣接リストで時間計算量はO(V+E)、訪問状態のメモリはO(V)です。再帰スタックの深さもO(V)になり得るため、大規模で深いグラフでは明示的スタック、または次の隣接頂点インデックスを保持するフレームを使用します。BFSのキューは幅の広いグラフで大きくなることがあるため、どちらが常に省メモリとは言えません。

全連結成分を探すときは全頂点を調べ、未訪問ならDFSを開始します。無重み最短経路にはBFS、非負重みにはダイクストラ法を用います。
