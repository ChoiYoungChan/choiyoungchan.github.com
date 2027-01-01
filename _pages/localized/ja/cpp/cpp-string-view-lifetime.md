---
layout: single
lang: ja
locale: ja-JP
title: "C++ std::string_view：文字列コピーを減らしつつ寿命エラーを防ぐ"
excerpt: "C++17で非所有参照、ダングリングビュー、解析コストとAddressSanitizerを学びます。"
description: "C++17で非所有参照、ダングリングビュー、解析コストとAddressSanitizerを学びます。"
permalink: /ja/cpp/cpp-string-view-lifetime/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 20:11:47 +0900
---

## コピーの削減と所有権の削除は異なる

文字列の一部を読む場合やHTTPヘッダー解析で、毎回 std::string::substr で新しい文字列を作る必要はありません。C++17 の std::string_view は元の文字配列の範囲を見る非所有オブジェクトです。範囲の生成・コピーは低コストですが、原本の寿命は延びません。

| 型 | 文字データの所有 | 部分文字列 |
| --- | --- | --- |
| std::string | 所有 | 新しい文字列を生成 |
| std::string_view | 非所有 | 原本の一部を参照 |
| const char* | 非所有 | ポインタだけでは長さを表せない |

## 1. コピーなしでkey=valueを解析

```cpp
#include <cassert>
#include <optional>
#include <string_view>
#include <utility>

using Pair = std::pair<std::string_view, std::string_view>;

std::optional<Pair> parse(std::string_view line) {
    const auto pos = line.find('=');
    if (pos == std::string_view::npos || pos == 0) {
        return std::nullopt;
    }
    return Pair{line.substr(0, pos), line.substr(pos + 1)};
}

int main() {
    const auto result = parse("region=us-east");
    assert(result && result->first == "region");
    assert(result->second == "us-east");
    assert(!parse("region"));
    assert(!parse("=value"));
    assert(parse("key=")->second.empty());
}
```

文字列リテラルは静的記憶期間を持つため、この例の戻り値は有効です。find は最悪時に入力長 n に比例して探索し、部分ビューの生成は O(1) です。所有文字列二つを返す場合は長さに比例したコピーが加わります。繰り返し参照する解析処理で有用です。

## 2. 危険な戻り値：ローカル文字列は関数の外に存在しない

```cpp
#include <string>
#include <string_view>

std::string_view bad() {
    std::string text(100, 'x');
    return std::string_view(text);
}
```

関数終了時に text は破壊されます。戻り値は存在しない文字を参照するため使用は未定義動作です。コンパイル成功は正しさを保証しません。

所有権が必要なら std::string を返し、呼出側が原本を保持する場合のみビューを使います。コンテナや非同期処理に保存すると原本の寿命の保証が難しいため、通常は所有文字列が適切です。

## 3. 原本の変更でもビューが無効になる

```cpp
std::string buffer = "alpha";
std::string_view prefix = buffer;
buffer.append(10000, 'z');
// ここで prefix を読まない。
// 原本から新しいビューを作る。
prefix = buffer;
```

append ではメモリの再割当てが起きる場合があります。変数のスコープが合うだけでは不十分で、文字の格納領域が移動・無効化されないことも必要です。

またビューの data() は必ずしもヌル終端ではありません。長さを渡さないC APIでは所有文字列へ変換するか、長さを受け取れるAPIかを確認します。

## 4. 検証方法

正常経路をコンパイルしてテストします。

```sh
g++ -std=c++17 -Wall -Wextra -Wpedantic -g \
    -fsanitize=address,undefined -fno-omit-frame-pointer main.cpp -o main
./main
```

独立した失敗再現プログラムで bad を呼び戻り値の先頭文字を読むと、AddressSanitizer が heap-use-after-free を検出する場合があります。最適化や実行環境によって検出は異なり、警告がないことは寿命規則の遵守を意味しません。

同じ入力で string パーサと view パーサの割当て回数と実行時間を繰り返し測ります。短い文字列の最適化がある実装では差が小さいため実際の要求サイズも含めます。

## 選択基準

- 呼出し範囲で読むだけなら view。
- 非同期キュー、キャッシュ、長期保存は所有 string。
- 可変原本に結びつくビューでは無効化規則を記述。
- コピー最適化より所有権と寿命契約を先に決める。

## 参考資料

- [C++標準草案: basic_string_view](https://eel.is/c++draft/string.view)
- [Clang AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html)
