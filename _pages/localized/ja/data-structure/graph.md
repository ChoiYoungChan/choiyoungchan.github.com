---
layout: single
lang: ja
locale: ja-JP
title: "グラフデータ構造：頂点、辺、隣接リストと隣接行列"
excerpt: "有向・無向グラフをモデル化し、C++の所有権を考慮した隣接リストを実装します。"
description: "有向・無向グラフをモデル化し、C++の所有権を考慮した隣接リストを実装します。"
permalink: /ja/data-structure/graph/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-13
last_modified_at: 2027-01-01
---

## グラフとは
グラフG=(V,E)は頂点と関係を示す辺で構成されます。都市と道路、ユーザーと友人関係、ページとリンクをモデル化できます。有向辺には方向があり、無向辺は双方向です。重み付き辺は費用、距離、時間などを表現します。

部分グラフは頂点と辺の部分集合です。単純な完全無向グラフは異なる全頂点対を結び、連結無向グラフには任意の頂点対をつなぐ経路があります。非連結なら複数成分を持ちます。閉路は開始頂点に戻る経路で、単純閉路では途中頂点は重複しません。木は連結かつ非巡回です。

## 1. 表現方式
隣接行列はV×Vセルを使用し、辺の有無を定数時間で確認でき、空間はO(V²)です。重み0を有効値とするなら辺なしを別の値で表します。隣接リストは各頂点の隣接頂点をO(V+E)空間で保持し、疎なグラフに適します。一般的なリストの辺検索はO(次数)です。

## 2. vectorによる隣接リスト（C++）
```cpp
#include <iostream>
#include <vector>
#include <stdexcept>

class Graph {
    std::vector<std::vector<int>> adj;
    bool directed;
public:
    Graph(int n, bool directed = true) : adj(n >= 0 ? n : throw std::invalid_argument("negative vertex count")), directed(directed) {}
    void addEdge(int u, int v) {
        if (v < 0 || v >= static_cast<int>(adj.size())) throw std::out_of_range("destination");
        adj.at(u).push_back(v);
        if (!directed) adj.at(v).push_back(u);
    }
    void printGraph() const {
        for (std::size_t u = 0; u < adj.size(); ++u) {
            std::cout << u << ":";
            for (int v : adj[u]) std::cout << " -> " << v;
            std::cout << '\n';
        }
    }
};
int main() {
    Graph g(4);
    g.addEdge(0, 1);
    g.addEdge(0, 2);
    g.addEdge(1, 2);
    g.addEdge(2, 0);
    g.addEdge(2, 3);
    g.printGraph();
}
```
元の有向グラフは0:1,2、1:2、2:0,3、3:空です。無向では逆向きも追加します。実務では挿入前に両端点を検証し、負の頂点数を巨大な符号なしサイズとして扱わないようにコンストラクタでも拒否します。

## 3. 連結ノードによる隣接リスト
```cpp
#include <iostream>
#include <memory>
#include <vector>
#include <stdexcept>

struct Node {
    int dest;
    std::unique_ptr<Node> next;
    explicit Node(int v) : dest(v) {}
};
class LinkedGraph {
    std::vector<std::unique_ptr<Node>> heads;
public:
    explicit LinkedGraph(int n) : heads(n >= 0 ? n : throw std::invalid_argument("negative vertex count")) {}
    void addEdge(int src, int dest) {
        if (dest < 0 || dest >= static_cast<int>(heads.size()))
            throw std::out_of_range("destination");
        auto node = std::make_unique<Node>(dest);
        node->next = std::move(heads.at(src));
        heads.at(src) = std::move(node);
    }
    void printGraph() const {
        for (std::size_t u = 0; u < heads.size(); ++u) {
            std::cout << u << ":";
            for (auto p = heads[u].get(); p; p = p->next.get())
                std::cout << " -> " << p->dest;
            std::cout << '\n';
        }
    }
};
int main() {
    LinkedGraph g(5);
    g.addEdge(0,1); g.addEdge(0,4); g.addEdge(1,2);
    g.addEdge(1,3); g.addEdge(1,4); g.addEdge(2,3); g.addEdge(3,4);
    g.printGraph();
}
```
2番目は元の先頭挿入方式を維持します。追加辺と逆順に隣接頂点が表示されます。unique_ptrで所有権を管理し、生ポインタを持つクラスのコピーで二重解放する危険を防ぎます。大規模ではvectorの方がキャッシュ効率に優れることがあり、極端に長い連結ノードの再帰的破棄には反復解放を検討します。

## 4. アルゴリズムと可視化
隣接リストのBFS・DFSはO(V+E)で到達可能性を求め、非負辺重みにはDijkstra法が適します。有向閉路の判定は無向グラフと異なります。孤立頂点、重複辺、自己ループ、対称性、非連結成分を確認します。

データ構造のグラフと統計グラフは別物です。ネットワーク図は関係を示しますが複雑になると読みづらくなります。棒グラフは量の比較、折れ線は時間変化、円グラフは意味のある全体に対する比率、散布図は2変数の関係に使います。軸や尺度による歪みにも注意して目的に合った表現を選びます。
