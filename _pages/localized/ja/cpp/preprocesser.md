---
layout: single
lang: ja
locale: ja-JP
title: "C++ プリプロセッサ：インクルード、マクロ、条件付きコンパイル"
excerpt: "前処理指令とコンパイル時の機能切り替えを学びます。"
description: "前処理指令とコンパイル時の機能切り替えを学びます。"
permalink: /ja/cpp/preprocesser/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-01
last_modified_at: 2027-01-01
---

## プリプロセッサとは

C++ の意味解析前に前処理指令の処理、マクロ展開、ヘッダの取り込みが行われます。翻訳フェーズの一部であり、必ず独立したプログラムとは限りません。指令は通常 # で始まり論理行の末尾で終わります。#include、#define、#if、#ifdef、#endif などがあります。リージョン折り畳み指令は標準ではなくコンパイラやエディタの拡張です。

## ヘッダの取り込み

山括弧は通常設定されたヘッダ探索先を利用し、引用符は通常ローカルまたはプロジェクト探索先から探します。正確な探索方法は実装依存です。

| ヘッダ | 主な用途 |
| --- | --- |
| iostream | 入出力ストリーム |
| string | std::string |
| chrono | 時刻と期間 |
| filesystem | ファイルシステム操作（C++17） |
| thread | スレッド |
| iomanip | 入出力書式 |
| fstream | ファイルストリーム |
| vector | std::vector |

## マクロと条件コンパイルの例

```cpp
#include <iostream>
#include <vector>
// #include "MemoryBlock.h" // Enable if the local header exists

#define FEATURE_DIAGNOSTICS 1

int main() {
#if FEATURE_DIAGNOSTICS
    std::cout << "Diagnostics enabled\n";
#endif
    std::vector<int> values{1, 2, 3};
    std::cout << values.size() << '\n';
}
```

マクロは #if の条件で展開されます。FEATURE_DIAGNOSTICS を 0 とするとその部分は除外されます。#ifdef は値に関係なく定義済みかを検査します。0 または 1 を指定する機能切替には #if が適しています。1 の場合は "Diagnostics enabled" と 3 が出力されます。

追加例は [C++ のマクロ](/cpp/define/) を参照してください。前処理に関係しない定数や処理には constexpr 値と型付き関数を優先します。ヘッダにはインクルードガードを設けて重複定義を防ぎ、機能切替の定義は一箇所にまとめると管理しやすくなります。
