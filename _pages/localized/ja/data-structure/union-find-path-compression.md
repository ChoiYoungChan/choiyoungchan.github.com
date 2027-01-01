---
layout: single
lang: ja
locale: ja-JP
title: "Union-Findと経路圧縮：DSUによる動的連結性"
excerpt: "サイズ併合、経路半減、償却計算量、無向グラフの閉路検出を学びます。"
description: "サイズ併合、経路半減、償却計算量、無向グラフの閉路検出を学びます。"
permalink: /ja/data-structure/union-find-path-compression/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 辺の追加ごとにグラフ全体を探索しない
ネットワークの辺を順に追加し、連結性を繰り返し調べる場合、毎回BFSを実行するのは高コストです。Union-Find（Disjoint Set Union、DSU）は併合のみを行う集合分割を効率よく管理します。各頂点は親木に属し、findは代表を返し、unionは代表同士を結合します。

## 1. Python実装
```python
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, x):
        if not 0 <= x < len(self.parent):
            raise IndexError(x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)

d = DSU(5)
assert d.union(0, 1)
assert d.union(1, 2)
assert d.connected(0, 2)
assert not d.connected(0, 3)
assert not d.union(2, 0)
assert d.components == 3
```
findで親を祖父に置き換えるpath halvingは経路を短縮します。union by sizeは小さい木を大きい木の下に接続し、深さの増加を抑えます。

## 2. 計算量
サイズ併合だけでも頂点の深さが増加するたびに所属木のサイズが最低2倍になるため、深さはO(log n)です。効率的な経路圧縮と組み合わせると一連の処理の償却コストはO(α(n))になります。αは逆Ackermann関数で非常にゆっくり増えます。これは操作列全体の評価で、各操作の最悪計算量が定数という意味ではありません。2配列の空間はO(n)です。

## 3. 無向閉路と最小全域木
無向辺の両端が既に同じ連結成分なら閉路ができ、unionはFalseを返します。Kruskal法は辺を重みの昇順に処理し、併合成功した辺のみ選びます。有向グラフの閉路判定にはこの方法は一般に適用できず、併合済み成分の分割や任意のオンライン削除にも対応しません。別構造やoffline dynamic connectivityを検討します。

## 4. 検証
孤立頂点の根、繰り返し併合で成分数が減らないこと、辺追加後のランダムな連結性をBFSと比較します。findの前後で親経路長を測って圧縮を観察します。併合順で代表番号は変わるため恒久的な外部IDとして利用しません。不正インデックスと頂点0件の契約も明確にします。

## 参考資料

- [Tarjan, Efficiency of a Good But Not Linear Set Union Algorithm (1975)](https://doi.org/10.1145/321879.321884)
- [Princeton Algorithms: Union-Find](https://algs4.cs.princeton.edu/15uf/)
