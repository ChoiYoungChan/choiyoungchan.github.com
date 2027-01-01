---
layout: single
lang: ja
locale: ja-JP
title: "C++ で atoi を実装する：空白、符号、オーバーフロー"
excerpt: "十進文字列を整数に変換する原理と、範囲を検査する実装を学びます。"
description: "十進文字列を整数に変換する原理と、範囲を検査する実装を学びます。"
permalink: /ja/cpp/atoi-function/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-08
last_modified_at: 2027-01-01
---

## atoi とは

従来の atoi は文字列から十進整数に変換します。先頭の ASCII 空白（9〜13 および 32）を読み飛ばし、任意の + または - を一つ受理し、最初の非数字の前まで読み取ります。ASCII の数字文字から '0'（48）を引くと数値が得られます。それまでの値を 10 倍して次の数字を足します。

元の例では動的確保した文字配列と scanf_s を用いて変換ループを説明していますが、符号付き整数のオーバーフローや解放漏れ、先頭空白が保持されない問題があります。以下の改良版は C++17 の getline、string_view、明示的な範囲チェックを使用します。

## 完全な範囲チェック付き実装

```cpp
#include <iostream>
#include <limits>
#include <optional>
#include <string>
#include <string_view>

std::optional<int> parse_atoi(std::string_view s) {
    auto white = [](char c) { return c == ' ' || (c >= '\t' && c <= '\r'); };
    std::size_t i = 0;
    while (i < s.size() && white(s[i])) ++i;
    bool negative = false;
    if (i < s.size() && (s[i] == '+' || s[i] == '-'))
        negative = s[i++] == '-';
    if (i == s.size() || s[i] < '0' || s[i] > '9') return std::nullopt;
    using U = unsigned int;
    const U limit = negative ? U(0) - U(std::numeric_limits<int>::min())
                             : U(std::numeric_limits<int>::max());
    U value = 0;
    while (i < s.size() && s[i] >= '0' && s[i] <= '9') {
        U digit = U(s[i++] - '0');
        if (value > (limit - digit) / 10) return std::nullopt;
        value = value * 10 + digit;
    }
    if (negative && value == limit) return std::numeric_limits<int>::min();
    return negative ? -static_cast<int>(value) : static_cast<int>(value);
}

int main() {
    std::string input;
    std::getline(std::cin, input);
    if (auto number = parse_atoi(input)) std::cout << *number << '\n';
    else std::cerr << "Invalid or out of range\n";
}
```

atoi 自体とは異なり parse_atoi は不正入力と範囲外を std::optional で報告します。例えば "  -42xyz" は数字の接頭部分を読み −42 を返します。乗算前に上限を検査するため、非対称な int の最小値も含めて符号付きオーバーフローを防ぎます。末尾まで厳密に検証するには i == s.size() の条件を追加します。

## 実行結果

### 符号なし：正の値

![元の例で正の十進整数を出力した画面](https://user-images.githubusercontent.com/40765022/183655415-9292426b-85e0-4f5a-8a85-b8de01a3104e.png)

### マイナス符号：負の値

![元の例で負の十進整数を出力した画面](https://user-images.githubusercontent.com/40765022/183655481-86186eb4-456a-4023-b893-16bd89c724e0.png)

"123"、"+56"、"-78"、"  -42xyz"、"abc" を試すと順に 123、56、−78、−42、エラーとなります。使用する環境の int の最大値・最小値と、その直外の値も検証します。

実務ではエラー情報を返す高速な std::from_chars を利用できます。ただし整数版は先頭空白やプラス符号を自動処理しないため、必要な入力文法は追加で実装します。
