---
layout: single
lang: ja
locale: ja-JP
title: "C++ std::variant と std::visit：複数の値型を安全に処理する"
excerpt: "C++17 の型付き共用体、visitor の網羅性、valueless 状態を例で理解します。"
description: "C++17 の型付き共用体、visitor の網羅性、valueless 状態を例で理解します。"
permalink: /ja/cpp/cpp-variant-visit-tagged-union/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:37:17 +0900
last_modified_at: 2027-01-01
---

## 一つの値が複数の具体的な型を取り得る場合

設定値が整数・文字列・真偽値のいずれかになるとします。基底クラスと派生型も一つの方法ですが、候補型がコンパイル時に固定されるなら C++17 std::variant が適しています。これは現在の候補型を追跡する型安全な共用体です。

## 1. 値の取得と visitor

```cpp
#include <variant>
#include <string>
#include <iostream>
#include <cassert>

using Setting = std::variant<int, std::string, bool>;

template <class... Ts>
struct Overloaded : Ts... {
    using Ts::operator()...;
};
template <class... Ts>
Overloaded(Ts...) -> Overloaded<Ts...>;

int main() {
    Setting value = std::string("dark");
    assert(std::holds_alternative<std::string>(value));

    std::visit(Overloaded{
        [](int n) { std::cout << "number:" << n << '\n'; },
        [](const std::string& s) { std::cout << "text:" << s << '\n'; },
        [](bool b) { std::cout << "flag:" << b << '\n'; }
    }, value);

    if (const auto* ptr = std::get_if<std::string>(&value))
        assert(*ptr == "dark");
}
```

std::get<T> は現在の候補が T でなければ bad_variant_access を投げます。std::get_if<T> はポインタまたは nullptr を返します。各候補の処理を記述するには std::visit が便利です。すべての候補の組合せで戻り値型が互換である必要があり、上の visitor はすべて void を返します。曖昧な変換を避けるため文字列型は明示的に生成しています。

期待される出力：

    text:dark

## 2. 候補型を増やす場合

Setting に double を追加する場合、visitor の処理も見直します。double 用オーバーロードがなくても暗黙の変換により既存関数が選ばれることがあるため、必ずコンパイルエラーになるとは限りません。網羅性が必要なら汎用 visitor 内で正確な型を検査し、未処理の型をコンパイル時エラーにします。

variant は最大候補を格納できる領域と型情報を維持します。文字列の動的領域は別に確保されます。多態型ポインタを variant に変えても常に高速・省メモリになるわけではなく、代表的なデータで計測が必要です。

## 3. 例外状態と空の値

候補型を変更するときに例外が発生すると、valueless_by_exception になる場合があります。各型のムーブ・交換の契約と例外時の状態を確認します。通常の「値なし」を表現するなら std::monostate または optional を使います。既定構築は通常、最初の候補を値初期化するので空を意味しません。

## 4. 設計比較とテスト

| 設計 | 選択基準 |
| --- | --- |
| variant | コンパイル時に候補型が固定 |
| 仮想関数の階層 | 共通の振る舞いを持つ拡張可能な派生型 |
| any | 実行時の明示的型確認を伴う汎用コンテナ |

全候補型の生成と変更、誤った get、visitor の結果、必要に応じた例外状態をテストします。候補型変更時にはシリアライズ形式の互換性も確認します。

## 参考資料

- [C++ Working Draft: variant](https://eel.is/c++draft/variant)
- [C++ Working Draft: variant visitation](https://eel.is/c++draft/variant.visit)
