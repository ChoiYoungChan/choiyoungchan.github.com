---
layout: single
lang: ja
locale: ja-JP
title: "全域木と最小全域木：クラスカル法とプリム法（C++）"
excerpt: "全域木、最小全域木、最短経路木を区別し、MSTアルゴリズムの実装と計算量を比較します。"
description: "全域木、最小全域木、最短経路木を区別し、MSTアルゴリズムの実装と計算量を比較します。"
permalink: /ja/algorithm/spanning-tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-02-13
last_modified_at: 2027-01-01
---

## 全域木と最小全域木
連結無向グラフの全域木とは、すべての頂点を含み、連結で閉路を持たない部分グラフです。頂点数Vなら辺は正確にV−1本です。これは連結性を確保する最小の辺数ですが、重みの総和が最小とは限りません。

最小全域木（MST）はさらに辺の重みの総和を最小にします。連結重み付き無向グラフには必ず存在し、複数の最適木が存在することもあります。

![グラフと全域木のイメージ](https://github.com/user-attachments/assets/9502cf15-6658-478c-b72b-d216d0f3cd9d)
出典：[Spanning tree, GeeksforGeeks](https://www.geeksforgeeks.org/spanning-tree/)。

## 1. クラスカル法
辺を重み順にソートし、異なるUnion-Find成分を結ぶ辺のみ追加します。ランク併合と経路圧縮で閉路を効率的に検査します。カット性質が正当性を保証します。主処理はソートのO(E log E)です。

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

例では0–1(1)、1–2(2)、2–3(4)が選ばれ総重みは7です。V−1本を選べなければ全域木は存在しませんが最小全域森は求められます。[クラスカル法の詳細](/algorithm/kruskal/)も参照してください。

## 2. プリム法
一つの頂点から開始し、未訪問頂点へ到達する最軽量の辺を順に追加します。優先度キューに始点を保持すれば実際に選択された辺を出力できます。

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

頂点0から始めても総重みは7です。辺を遅延登録するヒープ版の最悪時間はO(E log E)、キュー領域O(E)です。decrease-key可能なインデックス付きヒープではO(E log V)、行列版ではO(V²)となります。[プリム法の詳細](/algorithm/prim/)も参照してください。

## 比較
![クラスカル法とプリム法の比較図](https://github.com/user-attachments/assets/58203b66-4740-4dbe-a633-8434fcea4969)

| 項目 | クラスカル法 | プリム法 |
| --- | --- | --- |
| 戦略 | 全辺をソートし成分を併合 | 一つの連結木を拡張 |
| データ構造 | Union-Findと辺リスト | ヒープ＋隣接リスト、または行列 |
| 中間状態 | 森 | 連結した部分木 |
| 密グラフ | ソート負担が大きくなる | 行列O(V²)が有効な場合あり |
| 非連結グラフ | 自然に森を得る | 成分別に開始または失敗を通知 |

## 用途、限界、代替手段
MSTは配線・ネットワークリンク・クラスタリングなど、連結骨格の総コストを最小化したい場合に適しています。閉路と余分な接続をなくすと初期コストを抑えられますが、冗長性がないため辺一つの故障で分断されます。連結入力では全域木が存在しますが、頂点や重みの変更があれば一般には更新・再計算が必要です。

MSTは全頂点間の最短距離を保証しません。例えばAB=2、BC=2、AC=3ではMSTはABとBCを選びますが、A→Cの最短はAC（3、木上は4）です。非負重みの単一始点最短経路にはDijkstra、全点対にはFloyd–Warshallを検討します。重みを最適化しない全域木ならDFS/BFSでも得られます。

全頂点の連結、V−1本の辺、閉路なし、既知の小規模問題での総重みを確認します。同重み・負重み・非連結成分のテストでは独立した二つのアルゴリズムの結果を比較することも有用です。
