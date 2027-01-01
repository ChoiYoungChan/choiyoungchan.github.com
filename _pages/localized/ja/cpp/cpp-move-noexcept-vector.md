---
layout: single
lang: ja
locale: ja-JP
title: "C++ のムーブセマンティクスと noexcept：std::move がムーブを保証しない理由"
excerpt: "lvalue/rvalue、ムーブコンストラクタ、noexcept と move_if_noexcept を C++17 の例で確認します。"
description: "lvalue/rvalue、ムーブコンストラクタ、noexcept と move_if_noexcept を C++17 の例で確認します。"
permalink: /ja/cpp/cpp-move-noexcept-vector/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## std::move はメモリを移動するか

std::move(x) は x を右辺値として扱い、対応するコンストラクタや代入演算子を選択できるようにするキャストです。それ自体はコピーも記憶領域の移動も行いません。実際の動作は選択されるオーバーロードで決まります。

```cpp
#include <string>
#include <utility>

std::string a = "hello";
std::string b = std::move(a);
// b は "hello" を保持し、a は有効だが値は未規定。
a = "reused";
```

b は "hello" を保持します。ムーブ後の標準ライブラリの a は有効ですが、値は未規定です。"reused" の代入は可能ですが、常に空になると仮定してはいけません。

## 1. vector の再割り当てと noexcept

vector が再割り当てを行うと、既存要素を新しい領域に構築する必要があります。ムーブが例外を投げる可能性があり、コピーできる場合、強い例外保証を維持するために実装がコピーを選択することがあります。

```cpp
#include <iostream>
#include <utility>
#include <vector>

struct Item {
    std::vector<int> data;
    explicit Item(int n) : data(n) {}

    Item(const Item& other) : data(other.data) {
        std::cout << "copy\n";
    }
    Item(Item&& other) noexcept : data(std::move(other.data)) {
        std::cout << "move\n";
    }
};

int main() {
    std::vector<Item> items;
    items.emplace_back(1000);
    items.reserve(items.capacity() + 1);
}
```

要求容量が現在容量を超えるため reserve は再割り当てを行います。コピーとムーブのどちらのメッセージが出るかを観察し、noexcept を外して同じ標準ライブラリで比較しましょう。実装間の内部動作の違いは直ちに仕様違反を意味しません。

## 2. move_if_noexcept の契約

上の Item 型を用います。

```cpp
#include <type_traits>
#include <utility>

static_assert(std::is_nothrow_move_constructible_v<Item>);
static_assert(std::is_same_v<
    decltype(std::move_if_noexcept(std::declval<Item&>())), Item&&>);
```

ムーブ構築が例外を投げないか、コピーが不可能であれば右辺値参照を返します。それ以外ではコピー可能な const 左辺値参照を返します。実際に例外を投げ得る関数を高速化だけのために noexcept と宣言してはいけません。例外が外に伝播すると std::terminate が呼ばれます。

## 3. const と戻り値の落とし穴

```cpp
const std::string source = "payload";
std::string result = std::move(source);
```

std::move の結果は const std::string&& です。通常のムーブコンストラクタは元オブジェクトを書き換えるため、この型に束縛できず、コピーが選ばれます。また名前付きローカル変数を返す場合、return std::move(local); は NRVO を妨げることがあります。まず return local; を検討しましょう。

## 4. 検証と設計

コピー・ムーブの回数だけでなく、メモリ割り当てと実行時間を測ります。最適化設定、データサイズ、標準ライブラリを揃え、要素構築で例外が起きる場合も検証しましょう。所有権管理は標準コンテナや資源ハンドルに任せる Rule of Zero を優先し、不必要に特殊メンバ関数を自作しないことが大切です。

## 参考資料

- [C++ Working Draft: move, forward, move_if_noexcept](https://eel.is/c++draft/forward)
- [C++ Working Draft: vector capacity](https://eel.is/c++draft/vector.capacity)
