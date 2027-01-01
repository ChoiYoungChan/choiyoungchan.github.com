---
layout: single
lang: ja
locale: ja-JP
title: "C++ のデリゲートとコールバック：関数ポインタと呼び出し可能オブジェクト"
excerpt: "関数を値として保持し、型付きコールバックを実装する基本例です。"
description: "関数を値として保持し、型付きコールバックを実装する基本例です。"
permalink: /ja/cpp/delegate/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-12
last_modified_at: 2027-01-01
---

## デリゲートとは

デリゲートは呼び出し可能な処理を値として扱う仕組みです。処理完了後のコールバックや非同期処理の終了通知などに活用します。C++ には C# のような delegate キーワードはありませんが、関数ポインタ、関数オブジェクト、ライブラリ機能で同等の処理を構築できます。

関連記事：[Unity のデリゲート](https://choiyoungchan.github.io/unity%20code/unity-delegate/)、[C# のデリゲート](https://choiyoungchan.github.io/c%20sharp/delegate/)。

## 型付き関数ポインタの例

```C++
#include <iostream>

// Define the function signature for the delegate
typedef void (*MyDelegate)(int);

// Define a function that will be called by the delegate
void foo(int x) {
    std::cout << "foo(" << x << ")" << std::endl;
}

int main() {
    // Declare a variable to hold the delegate function pointer
    MyDelegate delegate = nullptr;

    // Set the delegate to point to the foo function
    delegate = &foo;

    // Call the delegate, which will call the foo function
    delegate(123);

    return 0;
}
```

MyDelegate は int を引数に取り void を返す関数の型です。&foo を代入した後 delegate(123) は foo を呼び出し、foo(123) と表示します。空になり得るコールバックは nullptr を検査してから呼び出します。生の関数ポインタはキャプチャした状態を保持できません。

## 状態を保持する callable

C++11 以降のラムダ式は状態をキャプチャできます。std::function<void(int)> は互換性のあるコピー可能な callable（キャプチャ付きラムダを含む）を保持できます。

    std::function<void(int)> callback = [bias = 10](int x) {
        std::cout << x + bias << '\n';
    };
    if (callback) callback(5); // 15

functional と iostream ヘッダが必要で、初期化付きキャプチャには C++14 以降が必要です。具体的な型が分かるなら、テンプレートで callable を受け取ることで型消去の負担を避けられる場合があります。非同期コールバックでは参照キャプチャの対象が呼び出しまで生存することを保証し、必要なら値をコピーしてください。

コールバックが自動的に非同期になるわけではありません。実行コンテキストは呼び出す側のコードで決まります。
