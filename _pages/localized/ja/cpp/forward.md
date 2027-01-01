---
layout: single
lang: ja
locale: ja-JP
title: "C++ 完全転送 std::forward：転送参照とオーバーロード"
excerpt: "推論された引数の値カテゴリを別の関数やコンストラクタへ渡す方法を学びます。"
description: "推論された引数の値カテゴリを別の関数やコンストラクタへ渡す方法を学びます。"
permalink: /ja/cpp/forward/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-04
last_modified_at: 2027-01-01
---

## 完全転送が重要な理由

汎用ラッパーやファクトリでは引数の値カテゴリを維持し、ラッパーがない場合と同じオーバーロードが選ばれるようにしたいものです。一時オブジェクトも引数名を得るとその名前を使った式が左辺値になり、意図しないコピーやオーバーロードにつながることがあります。

## 転送参照と参照の折り畳み

関数の T&& は、その文脈で T が推論される cv 修飾なしのテンプレート型パラメータなら転送参照です。int 左辺値を渡すと T=int& に推論され、参照の折り畳みで int& になります。int 右辺値を渡すと T=int となり int&& になります。名前付き arg は宣言型が int&& でも式としては左辺値です。

std::forward<T>(arg) は推論した T に従ってキャストし、左辺値・右辺値の意味を維持します。これは型推論、参照の折り畳み、ライブラリのオーバーロード契約によるもので、実行時判定ではありません。std::move は修飾に従いつつ右辺値へのキャストを行います。

## 完全な例

```cpp
#include <iostream>
#include <utility>
#include <memory>
#include <string>

void Foo(int& arg) { std::cout << "Foo(int&) called: " << arg << '\n'; }
void Foo(int&& arg) { std::cout << "Foo(int&&) called: " << arg << '\n'; }

template<class T>
void Wrapper(T&& arg) {
    Foo(std::forward<T>(arg));
}

template<class T, class... Args>
std::unique_ptr<T> make_owned(Args&&... args) {
    return std::make_unique<T>(std::forward<Args>(args)...);
}

int main() {
    int x = 10;
    Wrapper(x);
    Wrapper(20);
    auto text = make_owned<std::string>(3, 'a');
    std::cout << *text << '\n';
}
```

int の例では Wrapper テンプレートより前に Foo の定義を見えるようにし、元の非修飾名前探索の問題を修正しました。最初の Wrapper は Foo(int&) called: 10、次は Foo(int&&) called: 20、ファクトリは aaa を表示します。make_unique は C++14 以降です。

## 用途と注意

callable ラッパー、ファクトリ、emplace 型 API でコピーを減らし意図するオーバーロードを保持します。ムーブコンストラクタの推論されない右辺値参照引数は転送参照ではなく、通常メンバの移動には std::move、汎用転送コンストラクタには std::forward を使います。

すべての T&& が転送参照とは限りません（const T&& や型が既に確定したクラステンプレートの T&& など）。転送する引数だけを明示的に forward し、消費され得る同じオブジェクトを何度も転送しないようにします。戻り値や保存する参照の寿命にも注意し、意図する最後の移譲位置で転送します。
