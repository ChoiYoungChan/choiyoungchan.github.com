---
layout: single
lang: ja
locale: ja-JP
title: "C++ bits/stdc++.h：便利さ、移植性、安全な代替"
excerpt: "GCC の集約ヘッダを理解し、移植可能なプロジェクトで依存を明示します。"
description: "GCC の集約ヘッダを理解し、移植可能なプロジェクトで依存を明示します。"
permalink: /ja/cpp/bits-stdc/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-03
last_modified_at: 2027-01-01
---

## bits/stdc++.h とは

libstdc++ 実装が C と C++ の多数の標準ライブラリヘッダを集約した便利なヘッダです。GCC や一部の Clang/libstdc++ 構成で利用でき、競技プログラミングの短い解答を素早く書くのに役立ちます。C++ 標準ヘッダではなく、言語仕様や別の標準ライブラリで保証されません。

元の記事には次の歴史的なヘッダ一覧が掲載されています。実際の内容は実装バージョンや言語モードで変わります。

````#include <bits/stdc++.h>````

C ライブラリにはアサーション、文字関数、数学、文字列、時刻、数値限界など、C++ ライブラリには入出力、シーケンス、map/set、アルゴリズム、イテレータ、例外、メモリ、文字列などが含まれます。C++11 条件付きには atomic、thread、future、unordered コンテナなどがあります。互換ヘッダの提供状況は新しい言語モードで変化するものもあります。

## どう利用すべきか

このヘッダを元から提供する GCC/libstdc++ 環境で一時的な演習に利用することはできます。MSVC や libc++ 環境では、元の導入手順にあったように任意のコピーをダウンロードして Visual Studio のツールチェイン include フォルダに追加しないでください。未対応の依存、バージョン固有エラー、グローバルなインストール変更を招きます。

標準ヘッダを明示して記述します。

```cpp
#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> values{3, 1, 2};
    std::sort(values.begin(), values.end());
    for (int x : values) std::cout << x << ' ';
}
```

期待出力は 1 2 3 です。この版は非標準集約ヘッダを必要とせず、準拠した C++11 以降のツールチェインでコンパイルできます。

## ビルド時間と保守性

無関係なヘッダの取り込みは解析や依存関係の費用を増やすことがあります。製品コードでは直接依存の明示、安定したビルド、移植性を優先します。共通ヘッダのコンパイル負担が問題なら、グローバルなコンパイラディレクトリを手動で変更せず、ビルドシステムが対応するプリコンパイル済みヘッダを使います。既知の採点環境だけで動かす競技コードとは判断基準が異なります。
