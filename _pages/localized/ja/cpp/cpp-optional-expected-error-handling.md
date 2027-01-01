---
layout: single
lang: ja
locale: ja-JP
title: "C++ std::optionalとstd::expected：値の不在とエラーを区別する設計"
excerpt: "C++17のoptionalとC++23のexpected、整数解析、戻り値と例外の選択基準を実践します."
description: "C++17のoptionalとC++23のexpected、整数解析、戻り値と例外の選択基準を実践します."
permalink: /ja/cpp/cpp-optional-expected-error-handling/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:00:00 +0900
last_modified_at: 2027-01-01 11:00:18 +0900
---

## 失敗時に-1を返すとなぜ困るのか？

整数解析関数が変換に失敗すると-1を返す場合を考えます。入力文字列「-1」は有効な整数なので、呼び出し側は値だけで成功と失敗を区別できません。値の不在、具体的なエラー、正常な結果を型で表す設計が有用です。

## 1. 値の不在：std::optional

```cpp
#include <array>
#include <optional>
#include <string_view>

std::optional<int> find_index(std::string_view name) {
    const std::array<std::string_view, 3> names{"alpha", "beta", "gamma"};
    for (int i = 0; i < static_cast<int>(names.size()); ++i)
        if (names[i] == name) return i;
    return std::nullopt;
}
```

```cpp
auto pos = find_index("beta");
if (pos) {
    // *pos == 1
}
```

値が存在しないことが正常な場合、optionalは明確な表現です。見つからなかった詳細な理由を必要としない辞書検索などが例です。空のoptionalを逆参照すると事前条件に違反するため、先に確認します。value()は値がないと例外を送出する別のアクセサです。

## 2. エラーの理由を返す：std::expected

C++23標準ライブラリのexpected<T,E>は値とエラーを区別します。以下はstd::from_charsによる整数解析の例です。

```cpp
#include <charconv>
#include <expected>
#include <string_view>
#include <system_error>
#include <cassert>

enum class ParseError { Empty, Invalid, OutOfRange };

std::expected<int, ParseError> parse_int(std::string_view text) {
    if (text.empty()) return std::unexpected(ParseError::Empty);
    int result = 0;
    auto first = text.data();
    auto last = first + text.size();
    const auto r = std::from_chars(first, last, result);
    if (r.ec == std::errc::result_out_of_range)
        return std::unexpected(ParseError::OutOfRange);
    if (r.ec != std::errc{} || r.ptr != last)
        return std::unexpected(ParseError::Invalid);
    return result;
}

int main() {
    assert(parse_int("-1").value() == -1);
    assert(parse_int("0").value() == 0);
    assert(parse_int("12abc").error() == ParseError::Invalid);
    assert(parse_int("").error() == ParseError::Empty);
    assert(parse_int("999999999999999999999999999").error()
           == ParseError::OutOfRange);
}
```

整数解析のfrom_charsは先頭の空白を読み飛ばしません。前後に空白のある文字列を許容する場合は、別途トリムのルールを定義します。C++23とexpectedに対応する標準ライブラリが必要です。

## 3. 選択の基準

| 型・方式 | 適切な場面 |
|---|---|
| optional | 値が存在しない可能性があり、その理由は重要ではない |
| expected | 想定される複数の失敗を呼び出し側が区別する必要がある |
| 例外 | 呼び出し境界を越える失敗の伝達など、例外方針に従う処理 |
| センチネル | 外部契約で一意の値が明示されている場合 |

どの失敗もoptionalで表現すると原因が失われます。反対に単純な検索すべてに複雑なエラーenumを作る必要はありません。

## 4. テスト

境界値、負数、文字混在、空白、空文字列、数値範囲超過を含めます。呼び出し側で成功と失敗の経路が適切に処理されることを確認します。戻り値の型がエラーを表していても、成功したか確認することが重要です。

## 参考資料

- [C++標準草案：optional](https://eel.is/c++draft/optional)
- [C++標準草案：expected](https://eel.is/c++draft/expected)
- [C++標準草案：from_chars](https://eel.is/c++draft/charconv.from.chars)
