---
layout: single
lang: ja
locale: ja-JP
title: "C++ の可変長引数：va_list と可変長テンプレート"
excerpt: "可変長引数リストの実装と型安全性の違いを学びます。"
description: "可変長引数リストの実装と型安全性の違いを学びます。"
permalink: /ja/cpp/variable-parameters/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-11-21
last_modified_at: 2027-01-01
---

## 可変長引数リスト

呼び出しごとに引数数が変わる場合があります。C 形式の可変長引数は cstdarg ヘッダ（C では stdarg.h）で利用できます。既存 API との互換性に有用ですが、現代の C++ では可変長テンプレートがよく適しています。

void AddWidget(int count, ...) のように固定の名前付き引数の後に ... を置きます。std::va_list は実装定義の型であり、必ずポインタとは限りません。va_start は最後の名前付き引数で走査を初期化し、va_arg は既定昇格後の指定型で次の引数を読み状態を進め、va_end で走査を終了します。

## 使用例と正しい個数

```cpp
#include <cstdio>
#include <cstdarg>

void AddWidget(int count, ...) {
    std::va_list args;
    va_start(args, count);
    for (int i = 0; i < count; ++i) {
        std::printf("%d ", va_arg(args, int));
    }
    va_end(args);
    std::printf("\n");
}

template<class... Ts>
void print_widgets(Ts... values) {
    ((std::printf("%d ", values)), ...); // C++17, use int arguments
    std::printf("\n");
}

int main() {
    AddWidget(1, 10);
    AddWidget(2, 10, 20);
    AddWidget(3, 10, 20, 30);
    print_widgets(10, 20, 30);
}
```

期待される出力は 10、10 20、10 20 30 と最後のテンプレート例の行です。元の例では個数引数が一つ少なかったため修正しています。va_arg は残りの引数数・型を推測できず、個数や型の不一致は未定義動作になり得ます。既定の引数昇格にも注意し、float は double、多くの短い整数型は int に昇格します。

## 現代的な選択肢

可変長テンプレートはコンパイル時に引数パックを展開します。例の畳み込み式には C++17 が必要で、printf の書式に合わせ int だけを想定しています。汎用化する場合はストリーム出力や型制約を使います。同一型の引数ならコンテナや initializer_list が簡潔なこともあります。引数の不一致による問題を防ぐには型付きインターフェースを優先します。
