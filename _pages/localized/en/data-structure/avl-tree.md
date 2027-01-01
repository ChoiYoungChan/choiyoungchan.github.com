---
layout: single
lang: en
locale: en-US
title: "AVL trees: balance factors, four rotation cases and C++ implementation"
excerpt: "Maintain BST ordering and height balance with correct LL/RR/LR/RL rotations."
description: "Maintain BST ordering and height balance with correct LL/RR/LR/RL rotations."
permalink: /en/data-structure/avl-tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-07-25
last_modified_at: 2027-01-01
---

## What is an AVL tree?
AVL is a self-balancing binary search tree: every node has |height(left)−height(right)| ≤ 1. The balance factor is height(left)−height(right), so valid values are −1, 0, and 1. BST ordering is preserved: for unique keys, all left descendants are smaller and right descendants larger. The height is logarithmic, not necessarily the absolute minimum among all possible trees.
![AVL search tree with balanced subtrees](https://github.com/user-attachments/assets/d838abb8-cd4c-4408-a8cf-d6ae58f5bf8c)
Image source identified in the original article: GeeksforGeeks.

## 1. Four imbalance cases
| Case | Trigger | Correction |
|---|---|---|
| LL | Left subtree's left branch | Right rotation at unbalanced node |
| RR | Right subtree's right branch | Left rotation at unbalanced node |
| LR | Left subtree's right branch | Left rotation of left child, then right rotation |
| RL | Right subtree's left branch | Right rotation of right child, then left rotation |

LL and RR describe insertion paths, not rotation directions. A rotation changes parent-child edges locally without changing the inorder key sequence. Update the lower node's cached height first and then the new subtree root.

## 2. Runnable insertion implementation in C++
```cpp
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <memory>

struct Node {
    int key, height = 1;
    std::unique_ptr<Node> left, right;
    explicit Node(int k) : key(k) {}
};
using Ptr = std::unique_ptr<Node>;

int height(const Ptr& n) { return n ? n->height : 0; }
int balance(const Ptr& n) {
    return n ? height(n->left) - height(n->right) : 0;
}
void refresh(Node& n) {
    n.height = 1 + std::max(height(n.left), height(n.right));
}
Ptr rotateRight(Ptr y) {
    auto x = std::move(y->left);
    y->left = std::move(x->right);
    refresh(*y);
    x->right = std::move(y);
    refresh(*x);
    return x;
}
Ptr rotateLeft(Ptr x) {
    auto y = std::move(x->right);
    x->right = std::move(y->left);
    refresh(*x);
    y->left = std::move(x);
    refresh(*y);
    return y;
}
Ptr insert(Ptr node, int key) {
    if (!node) return std::make_unique<Node>(key);
    if (key < node->key) node->left = insert(std::move(node->left), key);
    else if (key > node->key) node->right = insert(std::move(node->right), key);
    else return node;
    refresh(*node);
    if (balance(node) > 1) {
        if (balance(node->left) < 0)
            node->left = rotateLeft(std::move(node->left));
        return rotateRight(std::move(node));
    }
    if (balance(node) < -1) {
        if (balance(node->right) > 0)
            node->right = rotateRight(std::move(node->right));
        return rotateLeft(std::move(node));
    }
    return node;
}
int validate(const Ptr& n, long long lo, long long hi) {
    if (!n) return 0;
    assert(lo < n->key && n->key < hi);
    int l = validate(n->left, lo, n->key);
    int r = validate(n->right, n->key, hi);
    assert(std::abs(l-r) <= 1);
    assert(n->height == 1 + std::max(l, r));
    return n->height;
}
void print(const Ptr& n) {
    if (!n) return;
    print(n->left); std::cout << n->key << ' '; print(n->right);
}
int main() {
    for (auto seq : {std::initializer_list<int>{30,20,10},
                    {10,20,30}, {30,10,20}, {10,30,20}}) {
        Ptr root;
        for (int k : seq) {
            root = insert(std::move(root), k);
            validate(root, -9223372036854775807LL, 9223372036854775807LL);
        }
        assert(root->key == 20);
        print(root); std::cout << '\n'; // 10 20 30
    }
}
```
Compile with C++17. The four sequences exercise every rotation case and yield root 20 and sorted traversal 10 20 30. Ownership is explicit with unique_ptr. The validator checks ordering, actual heights and balance at every insertion. Duplicates are ignored.

## 3. Complexity and application
Lookup, insertion and properly implemented deletion are O(log n) worst-case; each rotation is O(1). AVL strict balancing often benefits read-heavy ordered structures, though insertion/deletion costs include cached-height changes and rotations. Larger disk indexes usually use B-tree families rather than AVL due to page locality. AVL is valuable for in-memory ordered maps and range-oriented lookup.

## 4. Further testing
Compare randomized insertion searches/inorder output to std::set. Test monotone, reverse, repeated and alternating keys. Deletion is not implemented above; it requires removing a BST node, updating heights back to the root and applying balance-based rotations at each affected ancestor. Do not reuse insertion-only conditions tied to the removed key.
