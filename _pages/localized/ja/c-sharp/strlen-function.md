---
layout: single
lang: ja
locale: ja-JP
title: "C#文字列の長さ：Length、反復、Unicode文字要素"
excerpt: "学習用にstring.Lengthを再実装し、UTF-16単位と表示文字の違いを説明します。"
description: "学習用にstring.Lengthを再実装し、UTF-16単位と表示文字の違いを説明します。"
permalink: /ja/c-sharp/strlen-function/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-02-14
last_modified_at: 2027-01-01
---

## 文字列の長さ
C/C++のstrlenはC形式文字列のヌル終端まで走査します。C#のstring.Lengthは保持済みのUTF-16コード単位数を返す読み取り専用プロパティで、通常O(1)です。途中のヌル文字も数に含まれます。

## 1. 標準プロパティと学習用実装
```csharp
using System;
using System.Globalization;
using System.Linq;
using System.Text;

string str = "Hello, World!";
Console.WriteLine(str.Length); // 13

static int StringLength(string input)
{
    ArgumentNullException.ThrowIfNull(input);
    int length = 0;
    foreach (char ch in input) length++;
    return length;
}

Console.WriteLine($"Length of the string: {StringLength("sampleText")}"); // 10

string emoji = "A😀";
Console.WriteLine(emoji.Length); // 3 UTF-16 code units
Console.WriteLine(emoji.EnumerateRunes().Count()); // 2 Unicode scalar values
Console.WriteLine(StringInfo.ParseCombiningCharacters(emoji).Length); // 2 text elements
```
![sampleTextの長さを表示するコンソール出力](https://user-images.githubusercontent.com/40765022/232496467-c76a3cff-8274-40f5-b8cf-ad1a4928b81b.png)
元のsampleTextの長さは10です。foreachはcharを数えるのでLengthと一致しますが、O(n)かかります。実務では標準プロパティを使用してください。

## 2. Unicodeと表示文字
例の絵文字は2つのUnicodeスカラー値に対してUTF-16コード単位は3です。絵文字はサロゲートペアで表現されるためです。StringInfoでは複数のスカラーが組み合わさった文字要素も数えられます。バイト数ならEncoding.UTF8.GetByteCount(str)など目的のエンコーディングを使います。表示文字数を制限する場合、Lengthで任意位置を切断せず目的に合った単位を選びます。

## 3. 検証
空文字、ASCII、途中のU+0000、絵文字、結合アクセントをテストします。nullを拒否するか空として扱うか定義し、この例では拒否しています。シリアライズ、UI入力検証、ストレージ制限のどれかに応じて測定単位を選択します。
