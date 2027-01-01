---
layout: single
lang: ja
locale: ja-JP
title: "AVL木：バランス係数、4つの回転ケースとC++実装"
excerpt: "LL・RR・LR・RL処理によって探索順序と高さの平衡を維持する実装。"
description: "LL・RR・LR・RL処理によって探索順序と高さの平衡を維持する実装。"
permalink: /ja/data-structure/avl-tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-07-25
last_modified_at: 2027-01-01
---

## AVL木とは
AVL木はすべてのノードで|height(left)−height(right)| ≤ 1を維持する自己平衡二分探索木です。バランス係数はheight(left)−height(right)で、正常値は−1、0、1です。一意キーなら左部分木は小さく、右部分木は大きいという探索条件を保ちます。高さは対数になりますが、必ず絶対的な最小高さになるとは限りません。
![平衡した部分木を持つAVL木](https://github.com/user-attachments/assets/d838abb8-cd4c-4408-a8cf-d6ae58f5bf8c)
画像出典：元記事の表記によるGeeksforGeeks。

## 1. 4種の不平衡
| ケース | 発生位置 | 修復 |
|---|---|---|
| LL | 左部分木の左枝 | 不平衡ノードを右回転 |
| RR | 右部分木の右枝 | 不平衡ノードを左回転 |
| LR | 左部分木の右枝 | 左子を左回転、その後右回転 |
| RL | 右部分木の左枝 | 右子を右回転、その後左回転 |

LLとRRは挿入経路の名称であり回転方向ではありません。回転は間順序のキー列を変えずに局所的な親子接続を変更します。高さは下側のノードを先に、新しい部分木の根を後に更新します。

## 2. C++挿入の実行例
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
C++17でコンパイルします。4つの入力列で全回転ケースを実行し、根20、間順序10 20 30を得ます。unique_ptrで所有権を明示し、挿入のたびに探索条件、実際の高さ、平衡を検証します。重複キーは無視します。

## 3. 計算量と応用
検索、挿入、適切な削除はいずれも最悪O(log n)、回転自身はO(1)です。厳格な平衡により検索中心のメモリ内の順序付き構造で有用ですが、更新では高さ変更・回転が必要です。大きなディスクインデックスではページ局所性のためB木系が一般的で、AVLはメモリ内の順序マップや範囲向け検索に適します。

## 4. 追加検証
ランダム挿入の検索と間順序をstd::setと比較し、昇順・降順・重複・交互の入力をテストします。上の例は削除を実装していません。削除時は二分探索木の削除後に根方向へ高さを更新し、影響した各祖先で平衡に基づく回転を適用します。削除キーの位置だけに依存する挿入専用条件の流用は避けます。
