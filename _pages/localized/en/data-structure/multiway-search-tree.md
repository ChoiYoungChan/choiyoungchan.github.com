---
layout: single
lang: en
locale: en-US
title: "Multiway search trees: order, separator keys and balanced 2–3 tree insertion"
excerpt: "Generalize binary search trees and implement actual node splitting for an order-3 tree."
description: "Generalize binary search trees and implement actual node splitting for an order-3 tree."
permalink: /en/data-structure/multiway-search-tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-05-02
last_modified_at: 2027-01-01
---

## What is a multiway search tree?
An m-way search tree generalizes a binary search tree: a node can hold at most m−1 sorted keys and m children. Keys partition the search ranges. For ordered separators k0 < k1 < k2, the children cover below k0, between k0 and k1, between k1 and k2, and above k2. A binary search tree is the order-2 special case.

![Multiway search tree separating key ranges](https://github.com/user-attachments/assets/263061a1-5a57-44ae-b19c-7dd7f72a2795)
Image source identified in the original article: GeeksforGeeks.

A general multiway search tree is not necessarily balanced. Equal leaf depth and occupancy constraints belong to balanced variants such as B-trees and 2–3 trees. These invariants enable logarithmic height.

## 1. Variants and trade-offs
B-trees constrain node occupancy and keep leaves at the same depth, making them appropriate for database indexes. B+ trees keep record values at the leaves with internal separator keys and often link leaves for efficient ranges. B* trees redistribute between siblings and split jointly to improve occupancy. Larger nodes reduce disk page traversal but complicate insertion, deletion, distribution and node sizing.

For balanced trees, search accesses O(log n) levels when maximum order is fixed. Within a node, search may be linear or binary. Memory overhead depends on occupancy and pointer/key count; in external storage the main goal is fewer page reads.

## 2. Implement a real order-3 (2–3) search tree
The original example left splitting unimplemented and wrote outside a vector. For order 3, each stable node has one or two keys (except the empty root). Insert permits temporary three-key overflow, then promotes the middle key and splits into two one-key nodes. Bottom-up propagation avoids the issue of trying to pre-split a two-key node into two nonempty nodes.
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
Compile with a C++17 compiler. The sample prints sorted 10 through 70 and ignores a duplicate. Searching 30 succeeds and 99 fails. Node ownership is managed by unique_ptr. This is insertion, search and traversal only; deletion must handle redistribution, merging and a possibly shrinking root.

## 3. Validate structure
After random insertions, confirm each non-root has 1–2 keys, sorted separators, exactly keys+1 children for internal nodes, and all leaves at the same depth. Compare output with an ordered set. Balanced multiway search supports efficient large-scale lookups, but a hash map may be simpler when ordered ranges and disk locality do not matter.
