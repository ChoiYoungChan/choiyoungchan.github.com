---
layout: single
lang: ja
locale: ja-JP
title: "C++ static_assert：コンパイル時検証とテンプレート制約"
excerpt: "定数式のアサーションで型の不変条件違反をコンパイル時に検出します。"
description: "定数式のアサーションで型の不変条件違反をコンパイル時に検出します。"
permalink: /ja/cpp/static-assert/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-04-08
last_modified_at: 2027-01-01
---

## static_assert とは

C++11 で追加された static_assert は定数式の条件をコンパイル時に確認し、false の場合に診断を発生させます。実行時の assert マクロとは異なる言語機能です。常に true の式は有効であり、非依存コンテキストで常に false ならコンパイルに失敗します。元の説明では true が禁止と誤記されていたため修正します。

static_assert(条件, "メッセージ"); は C++11 から使用でき、C++17 ではメッセージも省略できます。テンプレートメタプログラミング、ABI の仮定、型特性、構成検証に利用します。

## 動作する例

```cpp
#include <iostream>
#include <type_traits>

template<class T>
void print(T value) {
    static_assert(std::is_integral<T>::value,
                  "print() requires an integral type.");
    std::cout << value << '\n';
}

int main() {
    static_assert(sizeof(char) == 1, "char has size one byte");
    static_assert(true); // C++17 permits omitted message
    print(10);
    // print("static_assert"); // Uncomment to observe compilation failure
    // static_assert(1 == 0, "error message"); // Always fails
}
```

通常のプログラムは 10 を出力します。print("static_assert") のコメントを外すと整数型でない型でテンプレートをインスタンス化して "print() requires an integral type." の診断が出ます。常に false の行もコメントを外せば失敗します。コンパイル失敗を意図するテストなので通常ビルドでは有効にしません。

## 実行時アサーションとの違い

static_assert は実行時にしか分からない入力値を検査できません。外部入力には検証とエラー処理、実行時不変条件のデバッグには assert を使います。NDEBUG で assert が無効になる場合があるため重要な副作用を含めないようにします。C++20 concepts でも一部の型制約を直接表現し、オーバーロードの診断を改善できます。
