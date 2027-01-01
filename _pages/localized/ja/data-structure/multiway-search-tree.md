---
layout: single
lang: ja
locale: ja-JP
title: "多分探索木：次数、分離キー、平衡2-3木の挿入"
excerpt: "二分探索木を一般化し、3分探索木の実際のノード分割をC++で実装します。"
description: "二分探索木を一般化し、3分探索木の実際のノード分割をC++で実装します。"
permalink: /ja/data-structure/multiway-search-tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-05-02
last_modified_at: 2027-01-01
---

## 多分探索木とは
m分探索木は二分探索木の一般化で、1ノードに最大m−1個の整列キーとm個の子を持てます。キーは探索区間を分割します。k0 < k1 < k2なら各子はk0未満、k0とk1の間、k1とk2の間、k2超を担当します。二分探索木は次数2の特殊例です。

![キー区間を分ける多分探索木](https://github.com/user-attachments/assets/263061a1-5a57-44ae-b19c-7dd7f72a2795)
画像出典：元記事の表記によるGeeksforGeeks。

一般の多分探索木が必ず平衡とは限りません。葉の深さが同じ、格納率の制約などはB木や2-3木のような平衡型の不変条件であり、対数的な高さを保証します。

## 1. 種類とトレードオフ
B木はノード占有を制約して葉の深さを揃え、DBインデックスに適します。B+木では内部は分離キー、レコード値は葉に保存し、葉をリンクして範囲検索を効率化します。B*木は兄弟間の再分配や共同分割で占有率を改善します。大きなノードはディスクページ読み込みを減らしますが、挿入・削除・分配・ノードサイズ管理は複雑です。

平衡木で次数を固定すると探索レベル数はO(log n)です。ノード内では線形または二分探索を選択し、空間オーバーヘッドは格納率や参照数に依存します。外部ストレージの主目的はページ読み込み削減です。

## 2. 実際に次数3の2-3木を実装
元の例は分割未実装でvectorの範囲外書き込みがありました。次数3では通常ノードに1～2キー（空の根を除く）を格納します。一時的に3キーになることを許可して中央値を親へ昇格し、1キーずつの2ノードへ分割します。ボトムアップなら2キーを事前分割して両側を非空にできない問題を避けられます。
```cpp
#include <algorithm>
#include <cassert>
#include <iostream>
#include <memory>
#include <optional>
#include <vector>

struct Node {
    std::vector<int> keys;
    std::vector<std::unique_ptr<Node>> children;
    bool leaf() const { return children.empty(); }
};
struct Split {
    int median;
    std::unique_ptr<Node> right;
};

// Allow temporary overflow (3 keys), then split bottom-up.
std::optional<Split> insert(Node& node, int key) {
    auto pos = std::lower_bound(node.keys.begin(), node.keys.end(), key);
    std::size_t i = pos - node.keys.begin();
    if (pos != node.keys.end() && *pos == key) return std::nullopt;
    if (node.leaf()) {
        node.keys.insert(pos, key);
    } else {
        auto split = insert(*node.children[i], key);
        if (!split) return std::nullopt;
        node.keys.insert(node.keys.begin() + i, split->median);
        node.children.insert(node.children.begin() + i + 1,
                             std::move(split->right));
    }
    if (node.keys.size() <= 2) return std::nullopt;
    auto right = std::make_unique<Node>();
    right->keys.push_back(node.keys[2]);
    int median = node.keys[1];
    node.keys.resize(1);
    if (!node.leaf()) {
        right->children.push_back(std::move(node.children[2]));
        right->children.push_back(std::move(node.children[3]));
        node.children.resize(2);
    }
    return Split{median, std::move(right)};
}
void add(std::unique_ptr<Node>& root, int key) {
    auto split = insert(*root, key);
    if (split) {
        auto parent = std::make_unique<Node>();
        parent->keys.push_back(split->median);
        parent->children.push_back(std::move(root));
        parent->children.push_back(std::move(split->right));
        root = std::move(parent);
    }
}
bool contains(const Node& node, int key) {
    auto it = std::lower_bound(node.keys.begin(), node.keys.end(), key);
    if (it != node.keys.end() && *it == key) return true;
    if (node.leaf()) return false;
    return contains(*node.children[it - node.keys.begin()], key);
}
void ordered(const Node& node) {
    for (std::size_t i = 0; i < node.keys.size(); ++i) {
        if (!node.leaf()) ordered(*node.children[i]);
        std::cout << node.keys[i] << ' ';
    }
    if (!node.leaf()) ordered(*node.children.back());
}
int main() {
    auto root = std::make_unique<Node>();
    for (int key : {10,20,30,40,50,60,70}) add(root, key);
    add(root, 30);
    assert(contains(*root, 30) && !contains(*root, 99));
    ordered(*root); // 10 20 30 40 50 60 70
}
```
C++17でコンパイルします。10～70が整列出力され、重複30は無視されます。30の検索は成功、99は失敗します。unique_ptrで所有権を管理します。挿入・検索・走査の例であり、削除には再分配、併合、根の縮小処理が必要です。

## 3. 構造を検証
ランダム挿入後に根以外の1～2キー、キー整列、内部ノードの子数=キー数+1、全葉の同じ深さを確認します。整列setと出力を比較してください。平衡多分探索木は大規模検索に適しますが、順序・範囲検索・ディスク局所性が不要ならハッシュマップが簡明です。
