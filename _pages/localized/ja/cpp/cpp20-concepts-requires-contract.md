---
layout: single
lang: ja
locale: ja-JP
title: "C++20 Concepts と requires：テンプレートの型契約を明確に表現する"
excerpt: "コンパイル時の条件、制約付きオーバーロード、requires 式と static_assert を実践します。"
description: "コンパイル時の条件、制約付きオーバーロード、requires 式と static_assert を実践します。"
permalink: /ja/cpp/cpp20-concepts-requires-contract/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:31:06 +0900
last_modified_at: 2027-01-01 14:32:31 +0900
---

## テンプレートのエラーが実装の深い位置で発生する場合

C++ テンプレートは複数の型に対するコード再利用を可能にします。しかし要求する操作をサポートしない型を渡すと、複雑なインスタンス化エラーが発生しやすくなります。C++20 Concepts は型の条件を宣言的に表現する言語機能です。

## 1. 標準 Concept を使う

```cpp
#include <concepts>
#include <cassert>

template <std::integral T>
constexpr T twice(T value) {
    return value + value;
}

static_assert(twice(5) == 10);

int main() {
    assert(twice(3L) == 6L);
    // twice(1.5); // integral の条件を満たさない
}
```

std::integral<T> は整数型を対象にします。bool も integral を満たすことに注意してください。数値演算で bool を除外したいなら追加制約を表現できます。また整数型だから加算のオーバーフローがなくなるわけではありません。

## 2. Concept を定義する

```cpp
#include <concepts>
#include <string>
#include <cstddef>

template <class T>
concept HasSize = requires(const T& item) {
    { item.size() } -> std::convertible_to<std::size_t>;
};

template <HasSize T>
std::size_t count_elements(const T& item) {
    return static_cast<std::size_t>(item.size());
}

static_assert(HasSize<std::string>);
static_assert(!HasSize<int>);
```

requires 式は実際のオブジェクトのメソッドを実行しません。要求する式が適格か、戻り値の制約を満たすかを確認します。std::convertible_to は変換要件を表しますが、size 値の実際の意味やオーバーフローの可能性までは自動検証しません。

## 3. 制約を満たすオーバーロードの選択

```cpp
template <typename T>
const char* describe(const T&) {
    return "generic";
}

template <HasSize T>
const char* describe(const T&) {
    return "sized";
}
```

HasSize を満たす型には、より制約の強いオーバーロードが選ばれる場合があります。複数のユーザー定義 Concept を組み合わせる際は、コンパイラが制約間の関係をどのように判断するかも重要です。論理的には同じ条件を別の表現で書くと制約の subsumption 規則によって曖昧になる可能性があります。共通 Concept の再利用を検討してください。

## 4. 何を検証すべきか

- 正常な型と意図的に除外する型に static_assert を適用。
- 式は有効だが意味が正しくない型の動作テスト。
- const、reference、move-only など実際の呼出し元の型条件を確認。
- C++20 対応コンパイラと標準ライブラリでビルド。

Concept は静的インターフェース契約を明確にしますが、動作の正しさを証明しません。ソートの比較関数が strict weak ordering を実際に満たすなど、意味的な要求には別途設計とテストが必要です。

## 参考資料

- [C++標準草案：Template constraints](https://eel.is/c++draft/temp.constr)
- [C++標準草案：Requires expressions](https://eel.is/c++draft/expr.prim.req)
