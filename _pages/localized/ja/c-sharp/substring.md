---
layout: single
lang: ja
locale: ja-JP
title: "C# Substring：境界、範囲、Javaとの違い"
excerpt: "部分文字列の安全な抽出、空範囲、UTF-16の境界を解説します。"
description: "部分文字列の安全な抽出、空範囲、UTF-16の境界を解説します。"
permalink: /ja/c-sharp/substring/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01
---

## 概要
Substringは不変文字列の原本を変えず一部分を返します。Substring(startIndex)は指定位置から末尾まで、Substring(startIndex,length)はUTF-16コード単位でlength個を返します。空文字や全範囲などの特例を除き新規文字列への割り当てが発生する場合があります。

## 1. 例と正しい境界条件
```csharp
using System;
string text = "Hello, C# Programming!";
Console.WriteLine(text.Substring(7)); // C# Programming!
Console.WriteLine(text.Substring(0, 5)); // Hello
Console.WriteLine(text.Substring(7, 2)); // C#
Console.WriteLine(text.Substring(text.Length) == ""); // True
Console.WriteLine(text.Substring(text.Length, 0) == ""); // True

foreach (var (start, length) in new[]{(-1, 1), (7, 20)})
{
    try { Console.WriteLine(text.Substring(start, length)); }
    catch (ArgumentOutOfRangeException e) { Console.WriteLine(e.ParamName); }
}

ReadOnlySpan<char> part = text.AsSpan(7, 2);
Console.WriteLine(part.SequenceEqual("C#")); // True
Console.WriteLine(text[7..9]); // C#
```
開始位置がLengthに等しい場合は有効で、長さ0なら空文字を返します。負の位置・長さ、Lengthを超える開始位置、残りより長い範囲はArgumentOutOfRangeExceptionになります。別途検証する場合は開始位置を確認後、length <= text.Length-startを使えばstart+lengthのオーバーフローを避けられます。

## 2. Javaとの違い
Javaのsubstring(beginIndex,endIndex)は排他的な終了インデックスで、長さではありません。対応するC#コードはSubstring(beginIndex,endIndex-beginIndex)です。C#のtext[begin..end]も終端を含みません。

## 3. 応用
固定形式の日時、UI入力、構造化テキストの一部を取り出せます。ただし日時やパスには専用パーサ、Path.GetExtension、GetDirectoryNameを用い、区切り文字を決めつけない方が確実です。頻繁な解析では割り当て不要のビューとしてAsSpanを検討します。

## 4. Unicodeとテスト
添字はUTF-16コード単位で、表示文字とは異なります。サロゲートペアを切断すると不正なスカラー列が生じるため、RuneやStringInfoで文字単位を考慮します。空範囲、正確な末尾、負引数、非常に大きい長さ、多言語入力をテストします。
