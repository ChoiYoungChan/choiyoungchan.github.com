---
layout: single
lang: ja
locale: ja-JP
title: "プリム法：ヒープ版と隣接行列版で最小全域木を求める（C++）"
excerpt: "連結した木を最小重みの辺で拡張し、ヒープと隣接行列の二つの正しい実装を比較します。"
description: "連結した木を最小重みの辺で拡張し、ヒープと隣接行列の二つの正しい実装を比較します。"
permalink: /ja/algorithm/prim/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-15
last_modified_at: 2027-01-01
---

## プリム法とは
重み付き連結無向グラフのMSTを求める貪欲法です。クラスカル法と異なり、一つの頂点から連結した木を少しずつ拡張します。

![プリム法の木の拡張イメージ](https://github.com/user-attachments/assets/40ffc2a1-23e2-4609-afdf-35b8113ce266)
出典：[University of Wisconsin computer science page](https://pages.cs.wisc.edu/~daeyeon/)。

## 動作手順
1. 任意の開始頂点を選択します。
2. 外へ向かう辺を最小優先度キューに登録するか、最小接続コストを保持します。
3. 最小重み候補を取り出します。終点が既に木にあれば破棄します。
4. そうでなければ実際の始点・終点の辺を採用し、新頂点と外部への辺を追加します。
5. 全頂点へ到達すれば終了です。先に候補が尽きたら非連結です。

カット性質に基づき、現在の木から外への最小重みの辺を安全に追加できます。各追加辺は新しい頂点を一つ加えるため木の連結性と非巡回性が保たれます。開始頂点や同重みの辺により異なるMSTを得ることがありますが総コストは同じです。

## 例1：隣接リストと最小ヒープ（C++）

~~~cpp
#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

struct Edge { int to, weight; };
int main() {
    const int n = 5;
    std::vector<std::vector<Edge>> adj(n);
    auto add = [&](int u, int v, int w) {
        adj[u].push_back({v,w}); adj[v].push_back({u,w});
    };
    add(0,1,2); add(0,3,6); add(1,2,3); add(1,3,8);
    add(1,4,5); add(2,4,7); add(3,4,9);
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

0–1(2)、1–2(3)、1–4(5)、0–3(6)が選ばれ、合計16です。親を隣接辺全体から後で推測すると誤った辺を出力し得るので、キュー内に始点を保持します。

辺を遅延登録する実装の最悪時間はO(E log E)、ヒープ領域O(E)です。decrease-keyに対応するインデックス付きヒープならO(E log V)にできます。

## 例2：隣接行列と配列（C++）

~~~cpp
#include <iostream>
#include <limits>
#include <vector>

int main() {
    const int n = 5, INF = std::numeric_limits<int>::max();
    std::vector<std::vector<int>> adj(n, std::vector<int>(n, INF));
    auto add = [&](int u, int v, int w) {
        adj[u][v] = adj[v][u] = w;
    };
    add(0,1,2); add(0,3,6); add(1,2,3); add(1,3,8);
    add(1,4,5); add(2,4,7); add(3,4,9);
    std::vector<int> key(n, INF), parent(n, -1);
    std::vector<bool> inTree(n, false);
    key[0] = 0;
    long long total = 0;
    for (int i = 0; i < n; ++i) {
        int u = -1;
        for (int v = 0; v < n; ++v)
            if (!inTree[v] && (u == -1 || key[v] < key[u])) u = v;
        if (u == -1 || key[u] == INF) {
            std::cout << "Disconnected graph\n"; return 1;
        }
        inTree[u] = true; total += key[u];
        if (parent[u] != -1)
            std::cout << parent[u] << " - " << u << ": " << key[u] << '\n';
        for (int v = 0; v < n; ++v)
            if (!inTree[v] && adj[u][v] < key[v]) {
                key[v] = adj[u][v]; parent[v] = u;
            }
    }
    std::cout << "Total " << total << '\n';
}
~~~

行列版は頂点ごとの最小候補の親を保持し、開始頂点も含めV回繰り返します。選択されるV−1本の総重みは同じく16です。時間O(V²)、行列領域O(V²)です。INFは辺がないことを示すため、実際の重みに同じ値を使いません。

## 長所と注意
プリム法は常に連結した部分木を維持し、中間状態を確認しやすいのが特徴です。密グラフでは行列版が適しており、クラスカル法の全辺ソートより有利な場合があります。疎グラフではヒープ版プリムとUnion-Findを使うクラスカルの双方が有効で、入力表現が判断材料になります。疎なデータに行列を使用すると領域を浪費します。非連結グラフは成分別に処理するか、MSTなしを明示します。

[クラスカル法](/algorithm/kruskal/)・[全域木](/algorithm/spanning-tree/)。
