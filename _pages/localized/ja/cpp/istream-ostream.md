---
layout: single
lang: ja
locale: ja-JP
title: "C++ istream と ostream：コンソール入力、書式指定、ファイル入出力"
excerpt: "入力トークンと行の検証、出力書式、ファイルストリームの正しい管理を学びます。"
description: "入力トークンと行の検証、出力書式、ファイルストリームの正しい管理を学びます。"
permalink: /ja/cpp/istream-ostream/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-10
last_modified_at: 2027-01-01
---

## C++ の標準ストリーム

istream は入力、ostream は出力を処理します。代表的な標準オブジェクトは cin と cout です。ファイル入出力では ifstream と ofstream を利用します。ストリーム抽象化により異なる入出力先に共通 API を適用できます。

## 1. 入力ストリーム

抽出演算子 >> は書式付き入力を連続して読み込みます。数値や単語の書式付き入力は通常先頭空白を読み飛ばします。getline は区切り文字までの一行を、途中の空白も含めて読みます。eof()、fail()、bad()、あるいは bool としてストリーム状態を確認できます。

数値を >> で読み取ると改行や後続文字が残ることがあります。引数なし ignore() は一文字しか捨てず、残りの行全体を確実に捨てるものではありません。意図的に次行へ移る場合は ignore(最大 streamsize, '\n') を使います。不正入力時は clear() で失敗フラグを解除した上で不要入力を捨てますが、基盤の I/O 障害自体を修復するわけではありません。

## 2. 出力ストリーム

挿入演算子 << で出力を連結できます。'\n' は改行を挿入し、std::endl は改行と flush を行います。flush() は明示的なバッファ出力要求ですが、ディスク永続化を保証しません。std::hex、std::dec、std::fixed、std::setprecision などで書式を変更できます。一部の状態は持続するため適宜戻します。

## 3. コンソールとファイルの例

```cpp
#include <iostream>
#include <fstream>
#include <string>
#include <limits>
#include <iomanip>

int main() {
    int number;
    std::string text;

    std::cout << "Enter an integer: ";
    if (!(std::cin >> number)) {
        std::cin.clear();
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
        std::cerr << "Invalid integer\n";
        return 1;
    }

    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
    std::cout << "Enter a sentence: ";
    if (!std::getline(std::cin, text)) return 1;

    std::cout << "Integer: " << number << '\n';
    std::cout << "Sentence: " << text << '\n';
    std::cout << "Hex: " << std::hex << number << std::dec << '\n';
    std::cout << "Decimal: " << std::fixed << std::setprecision(2) << 3.14159 << '\n';

    {
        std::ofstream outfile("output.txt");
        if (!outfile) { std::cerr << "Cannot open output\n"; return 1; }
        outfile << "Hello, File!\n";
        outfile.close();
        if (!outfile) { std::cerr << "Write failed\n"; return 1; }
    }

    std::ifstream infile("output.txt");
    std::string content;
    if (!std::getline(infile, content)) {
        std::cerr << "Cannot read file\n";
        return 1;
    }
    std::cout << "File content: " << content << '\n';
}
```

10 と次行に "Hello world" を入力すると、10、文章全体、16 進数 a、小数 3.14、File content: Hello, File! が表示されます。入力とファイル状態を検証します。出力ストリームは遅延エラーも検出するため明示的に close して状態を確認しますが、通常のスコープ離脱では RAII がファイルを閉じます。入力ストリームも一行を読み自動で破棄されます。

## 4. 実務上の注意

不正な数値、空行、末尾空白、ファイル欠落、書き込み権限エラーをテストします。!eof() だけでループを制御せず、抽出操作の成功を判定します。不要な std::endl の繰り返しによるフラッシュを避けます。再利用関数は cin/cout 固定ではなく std::istream& または std::ostream& を受け取り、テストでは istringstream/ostringstream を渡すこともできます。
