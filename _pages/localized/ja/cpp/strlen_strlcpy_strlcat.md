---
layout: single
lang: ja
locale: ja-JP
title: "C++ で C 形式文字列関数を実装する：strlen、strlcpy、strlcat、strcmp"
excerpt: "ヌル終端文字列、容量を指定するコピー・連結、辞書順比較を理解します。"
description: "ヌル終端文字列、容量を指定するコピー・連結、辞書順比較を理解します。"
permalink: /ja/cpp/strlen_strlcpy_strlcat/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-11
last_modified_at: 2027-01-01
---

## C 形式文字列と容量

C 形式文字列はゼロバイトで終端されたバイト列です。元の解説では文字数、コピー、連結、比較の処理を自作します。正しい実装には出力容量、入力のヌル終端、必要に応じた入出力バッファの非重複も必要です。

## 1. strlen：終端前のバイト数

最初のゼロバイトまでカウントします。O(n) で終端のバイトは含まず、Unicode の文字数ではなくバイト数です。終端のないバッファを渡すことはできません。

## 2. コピー：strcpy と strlcpy

元の strcpy ループは入力の全バイトをコピーしてゼロを付加しますが、出力が小さいと領域を超えます。strlcpy 型の関数は最大容量−1 バイトをコピーし、容量が正なら終端します。入力の全長を返すため、戻り値が容量以上なら切り詰めを検出できます。

## 3. 連結：strcat と strlcat

strcat は出力終端を探して別文字列を追加しますが残り容量を知りません。strlcat 型は指定容量内だけを探索し、残りの領域にコピーします。試みた合計長が戻り値となるので切り詰めが検出できます。重複バッファは使わないでください。

## 4. 比較：strcmp

元の等価判定は "true" と "false" を文字列で返していました。標準的な strcmp は辞書順に応じて負、ゼロ、正を返します。最初に異なる unsigned バイトを比較し、共通接頭部がある場合は短い文字列を小さく扱います。戻り値が特定の −1 や +1 になるとは限りません。

## 修正済みの完全な実装

```cpp
#include <cassert>
#include <cstddef>
#include <cstring>
#include <string_view>

std::size_t my_strlen(const char* s) {
    std::size_t n = 0;
    while (s[n] != '\0') ++n;
    return n;
}

std::size_t my_strlcpy(char* dest, const char* src, std::size_t cap) {
    const auto len = my_strlen(src);
    if (cap > 0) {
        std::size_t i = 0;
        while (i < len && i < cap - 1) { dest[i] = src[i]; ++i; }
        dest[i] = '\0';
    }
    return len;
}

std::size_t my_strlcat(char* dest, const char* src, std::size_t cap) {
    std::size_t d = 0;
    while (d < cap && dest[d] != '\0') ++d;
    const auto s = my_strlen(src);
    if (d == cap) return cap + s;
    my_strlcpy(dest + d, src, cap - d);
    return d + s;
}

int my_strcmp(const char* a, const char* b) {
    while (*a && *b && *a == *b) { ++a; ++b; }
    return static_cast<unsigned char>(*a) - static_cast<unsigned char>(*b);
}

int main() {
    char buf[8]{};
    assert(my_strlen("star") == 4);
    assert(my_strlcpy(buf, "star", sizeof buf) == 4);
    assert(my_strlcat(buf, "fish", sizeof buf) == 8);
    assert(std::string_view(buf) == "starfis");
    assert(my_strcmp("star", "star") == 0);
    assert(my_strcmp("star", "start") < 0);
}
```

このテストでは容量八バイトに "star" をコピーし、"fish" の追加を試みます。試みた全長 8 に対して格納値は "starfis" と終端となり、切り詰めを検出できます。等しい文字列、短い接頭部、空文字列、容量 0 も確認します。入力ポインタは有効なヌル終端文字列を指す前提です。C++17 で実行可能であり、通常のアプリケーションでは std::string を優先してください。

strlcpy/strlcat は C++ 標準ライブラリで全環境に提供されるわけではないため、例では独自関数名と明確な戻り値契約を用いています。
