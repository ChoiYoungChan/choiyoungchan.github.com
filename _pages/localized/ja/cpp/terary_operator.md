---
layout: single
lang: ja
locale: ja-JP
title: "C++ 条件演算子（?:）：基本文法・値の選択・読みやすい例"
excerpt: "三項条件演算子と if 文を選ぶ基準を学びます。"
description: "三項条件演算子と if 文を選ぶ基準を学びます。"
permalink: /ja/cpp/terary_operator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-12
last_modified_at: 2027-01-01
---

## 三項条件演算子

条件演算子は condition ? expression_if_true : expression_if_false と記述します。条件の真偽により後二つの式のうち一方だけが評価されます。これは三つのオペランドを取る C++ の演算子です。単純な値の選択を長い if/else で書くより簡潔な場合に便利です。

## 基本と応用例

```cpp
#include <cstdio>

int main() {
    int a = 10, b = 15;
    std::printf("%s\n", a < b ? "b is larger" : "a is at least b");
    int c = (a > b) ? 1 : 0;
    int d = 0;
    std::printf("c = %d, d = %d\n", c, d);

    (a < b) ? (c = 5) : (d = 6);
    std::printf("c = %d, d = %d\n", c, d);

    (a > b) ? (c = 38) : (c = 75, d = 20);
    std::printf("c = %d, d = %d\n", c, d);

    if (a < b) {
        std::printf("conditional branch\n");
        c = a;
        d = 72;
    } else {
        c = 13;
    }
    std::printf("c = %d, d = %d\n", c, d);
}
```

a=10、b=15 なので最初の出力は b が大きいことを正しく示します。c = (a > b) ? 1 : 0 の結果は 0 です。次の別変数への条件付き代入では c が 5 となり、その後のコンマ演算子の枝では c=75、d=20 となります。最後は等価な if/else で c=10、d=72 に変更します。

元の例はコンマ演算子による複数代入も示していますが、副作用の多い式は読みにくくなります。複数の処理には if 文を使う方が通常明確です。const int minimum = a < b ? a : b; のような短い値の選択に三項演算子を使いましょう。値の二つの分岐は言語規則に従って互換の型・値カテゴリを持つ必要があります。深いネストは避け、選択されない枝は実行されないことを覚えておきます。
