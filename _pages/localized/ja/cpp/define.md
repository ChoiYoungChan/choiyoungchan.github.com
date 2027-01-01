---
layout: single
lang: ja
locale: ja-JP
title: "C++ の #define マクロ：置換、落とし穴、constexpr 代替"
excerpt: "オブジェクト形式・関数形式マクロと型付き constexpr の適切な使い分けを学びます。"
description: "オブジェクト形式・関数形式マクロと型付き constexpr の適切な使い分けを学びます。"
permalink: /ja/cpp/define/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-16
last_modified_at: 2027-01-01
---

## #define とは

マクロは前処理トークン列に名前を付ける機構で、引数を持つこともできます。意味のある定数名は可読性を高めますが、マクロ自体に型や通常の C++ スコープはありません。変数オブジェクトとして格納されるのではなく意味解析前に展開されます。マクロ定数が constexpr 値より本質的に速いわけではなく、コンパイラは両方を最適化できます。

## 基本と関数形式の例

```cpp
#include <iostream>
#define PI 3.141592
#define SQUARE(x) ((x) * (x))

constexpr double pi = 3.141592;
template<class T> constexpr T square(T x) { return x*x; }

int main() {
    std::cout << PI << ' ' << pi << '\n';
    std::cout << SQUARE(2 + 3) << '\n'; // 25
    int n = 3;
    std::cout << square(n++) << ' ' << n << '\n'; // 9 4
}
```

PI は 3.141592 というトークンに展開されます。SQUARE は 2+3 のような式を扱うため引数と全体を括弧で囲みます。それでも SQUARE(n++) では二重に引数を評価し未定義動作となる可能性があるので避けます。型付き square 関数では評価は一度だけです。

## 良くないマクロ使用

元の記事では main の開始、最後の中括弧、出力文を独自マクロで定義し、それらだけでプログラムを書く例を示しています。トークン置換で実行できますが、読者から通常の C++ 構文を隠し、コンパイルエラーの診断も難しくします。独自マクロで言語構文を置き換えるべきではありません。

## 型付き代替を優先する

定数には constexpr 変数、計算には inline constexpr 関数やテンプレートを利用し、マクロは条件付き前処理や互換性切替などに限定します。明確なマクロ名を用い、副作用のある引数や他ヘッダとの名前衝突に注意してください。
