---
layout: single
lang: ja
locale: ja-JP
title: "クラスカル法：Union-Findで最小全域木を求める（C++）"
excerpt: "辺をソートし、経路圧縮とランク併合を備えるUnion-Findで最小全域木を構築します。"
description: "辺をソートし、経路圧縮とランク併合を備えるUnion-Findで最小全域木を構築します。"
permalink: /ja/algorithm/kruskal/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-15
last_modified_at: 2027-01-01
---

## クラスカル法とは
重み付き連結無向グラフの最小全域木（MST）を求める貪欲法です。閉路を作らない最小重みの辺を順番に選び、V−1本の辺で全頂点を接続し、重みの総和を最小化します。頂点間の最短距離を求める問題ではありません。

![クラスカル法の辺選択のイメージ](https://github.com/user-attachments/assets/8223da35-bfb8-4efe-8a6e-14221614a991)
出典：[C Data Structures, O'Reilly](https://www.oreilly.com/library/view/c-data-structures/9781788833738/a2714e77-af8c-494a-a485-df5521ced3f0.xhtml)。

## 手順と正当性
1. 全辺を重みの昇順にソートします。
2. 最初は各頂点が独立した集合です。
3. 辺(u,v)の両端が異なる集合であれば結果へ追加し、二つの集合を併合します。
4. V−1本選択するか全辺を確認したら終了します。

選択した辺は常に森を構成します。カット性質により、森を分断しないカットを横切る最小重みの辺はあるMSTに安全に追加できます。Union-Findで森全体を探索せず閉路を検出します。経路圧縮とランク併合を組み合わせると償却計算量は逆アッカーマン関数で表され、ほぼ定数です。

## C++コード例
元記事の例はC#ではなくC++です。ランク併合、完了時の終了、非連結入力の検出を追加しました。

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
        {0,1,10}, {0,2,6}, {0,3,5}, {1,3,15}, {2,3,4}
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

選択される辺は2–3(4)、0–3(5)、0–1(10)、総重みは19です。非連結の場合は最小全域森が得られますが、一つの全域木は作れません。

## 計算量と比較
ソートにO(E log E)、Union-FindにO(E α(V))がかかり、全体はO(E log E)、DSUの領域はO(V)に辺情報が加わります。辺リスト形式の疎グラフに適しています。Primのヒープ版は隣接リスト、隣接行列版はO(V²)で密グラフに適する場合があります。両者は正しいMSTを求め、同じ重みの辺があると異なるMSTになることがありますが総重みは同じです。

クラスカル法は実装が比較的明快で森の構築にも使えます。一方、全辺のソートが必要で、中間状態は複数の木になるため一つの連結した部分木とは限りません。入力表現と計算量を基準に選びましょう。

[プリム法](/algorithm/prim/)・[全域木](/algorithm/spanning-tree/)。
