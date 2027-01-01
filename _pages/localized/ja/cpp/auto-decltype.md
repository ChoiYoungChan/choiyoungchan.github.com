---
layout: single
lang: ja
locale: ja-JP
title: "C++ の型推論 auto と decltype：参照、const、値カテゴリ"
excerpt: "auto と decltype、括弧の有無、安全な戻り値型をコンパイル時の例で比較します。"
description: "auto と decltype、括弧の有無、安全な戻り値型をコンパイル時の例で比較します。"
permalink: /ja/cpp/auto-decltype/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-03
last_modified_at: 2027-01-01
---

## 概要

C++ の型推論は可読性とジェネリックプログラミングに役立ちます。auto は初期化式に基づいて変数型を推論し、decltype は式の形式と値カテゴリから型を得ます。似ていますが同一ではありません。

## 1. auto と参照

通常の auto は参照と最上位 const/volatile を除き値をコピーします。auto& は参照先の修飾を保持します。ポインタの指し先の const は最上位修飾ではないので、const int* から auto は const int* を推論します。初期化式から推論する auto&& では参照の折り畳みにより int 左辺値から int&、右辺値から int&& が得られます。名前付き右辺値参照はその名前を式として用いると左辺値です。

auto は長いイテレータ宣言と C++14 のジェネリックラムダ引数を短縮します。範囲 for の auto はコピーし、変更不要でコピーが重い場合は const auto& が適しています。

## 2. decltype と括弧

括弧のない識別子またはメンバアクセス式では宣言された型を返します。それ以外では左辺値なら T&、xvalue なら T&&、prvalue なら T です。そのため decltype(n) と decltype((n)) は異なり得ます。const オブジェクトに対し decltype(pp->x) は宣言型 int、decltype((pp->x)) は const int& となります。

## 3. 戻り値型推論と寿命

decltype(a*b) のような後置戻り値型で混合型の算術演算を扱えます。関数が const 参照を返す時、普通の auto は参照を除きますが decltype は保持します。一時オブジェクトや値渡しされた局所変数への参照を返してはいけません。元の例にあったダングリング参照を修正しました。条件演算子の両枝が同一型の左辺値なら左辺値となることがあり、int と double の混合ではこの例は double の prvalue となります。copy_min は std::remove_reference_t により値型を返します。

## 4. 実行可能な検証（C++17）

```cpp
#include <iostream>
#include <vector>
#include <utility>
#include <type_traits>

struct Point { int x = 42; };
template<class A, class B>
auto multiply(A a, B b) -> decltype(a*b) { return a*b; }

template<class A, class B>
auto copy_min(A a, B b) -> std::remove_reference_t<decltype(a < b ? a : b)> {
    return a < b ? a : b;
}

const int& stable() { static const int value = 123; return value; }

int main() {
    int n = 40;
    const int c = 42;
    const int& ref = n;
    auto copy = ref;
    auto& alias = ref;
    auto&& l = n;
    auto&& r = 42;
    auto&& moved = std::move(n);
    static_assert(std::is_same_v<decltype(copy), int>);
    static_assert(std::is_same_v<decltype(alias), const int&>);
    static_assert(std::is_same_v<decltype(l), int&>);
    static_assert(std::is_same_v<decltype(r), int&&>);
    static_assert(std::is_same_v<decltype(moved), int&&>);

    volatile int v = 10;
    auto vcopy = v;
    volatile auto vkept = v;
    const int* p = &c;
    auto pcopy = p;
    static_assert(std::is_same_v<decltype(pcopy), const int*>);

    const Point pt{};
    const Point* pp = &pt;
    static_assert(std::is_same_v<decltype(c), const int>);
    static_assert(std::is_same_v<decltype((n)), int&>);
    static_assert(std::is_same_v<decltype(pp->x), int>);
    static_assert(std::is_same_v<decltype((pp->x)), const int&>);

    std::vector<int> vec{10, 20};
    for (auto it = vec.cbegin(); it != vec.cend(); ++it) std::cout << *it << ' ';
    for (const auto& x : vec) std::cout << x << ' ';
    auto first = vec[0];
    decltype(vec[0]) second = vec[0];
    second = 5;
    static_assert(std::is_same_v<decltype(stable()), const int&>);

    double a = 3.14, b = 9.8;
    static_assert(std::is_same_v<decltype(a < b ? a : b), double&>);
    static_assert(std::is_same_v<decltype(n < b ? n : b), double>);
    static_assert(std::is_same_v<decltype(copy_min(a,b)), double>);

    auto sum = [](auto x, auto y) { return x + y; };
    std::cout << '\n' << sum(1.1,5) << ' ' << multiply(2,3) << '\n';
    std::vector<int> empty;
    static_assert(std::is_same_v<decltype(empty[0]), int&>);
}
```

元の例を統合し、誤記や未初期化読み出し、ダングリング参照を修正しました。すべての static_assert が通ることを期待します。decltype(empty[0]) は非評価オペランドであり、実行時に空 vector を添字アクセスするわけではありません。最初の要素のコピーと二つ目の参照は、変更時に動作が異なります。

## 5. 比較

![auto と decltype を比較する元の図](https://github.com/user-attachments/assets/187ac3a9-25d2-4185-ab7a-67fc4a320339)

| 式 | 推論型 |
| --- | --- |
| auto copy = const_ref | int |
| auto& alias = const_ref | const int& |
| decltype(n) | int |
| decltype((n)) | int& |
| auto p = const_int_ptr | const int* |

局所的な値には auto、別名参照には明示的な参照形式、正確な式の型が API 契約なら decltype を利用します。C++14 の decltype(auto) も decltype 規則を保持するため、括弧付き局所変数を返すと誤ってダングリング参照になる場合があります。
