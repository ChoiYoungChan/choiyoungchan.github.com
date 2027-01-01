---
layout: single
lang: ja
locale: ja-JP
title: "C#拡張メソッド：既存クラスを変更せず機能を追加"
excerpt: "静的拡張メソッドの宣言と正しい呼び出し、nullとカルチャの扱いを学びます。"
description: "静的拡張メソッドの宣言と正しい呼び出し、nullとカルチャの扱いを学びます。"
permalink: /ja/c-sharp/extension-method/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-01-15
last_modified_at: 2027-01-01
---

## 概要
拡張メソッドは既存型のソースを変更せず呼び出せる機能を追加します。スマートフォンにアクセサリを付けるように、実装を開かず利用方法を拡張します。従来の宣言形式では非ジェネリックなstaticクラス内のstaticメソッドとして、最初の引数にthisを付けます。LINQでも広く使われます。

## 1. 先頭文字を大文字にする
```csharp
using System;

public static class StringExtension
{
    public static string? MakeFirstLetterUpperCase(this string? input)
    {
        if (string.IsNullOrEmpty(input)) return input;
        return char.ToUpperInvariant(input[0]) + input.Substring(1);
    }
}

public class Program
{
    public static void Main()
    {
        string input = "hello, world!";
        Console.WriteLine(input.MakeFirstLetterUpperCase());
        Console.WriteLine(StringExtension.MakeFirstLetterUpperCase(input));
    }
}
```
どちらもHello, world!を表示します。最初はインスタンス形式、次は静的メソッドとして直接呼び出しています。引数が一致していれば後者も正しい使い方です。拡張メソッドは型の実際のメンバを変更せず、private状態にもアクセスできません。

## 2. 注意点
適用可能なインスタンスメソッドが優先されます。拡張メソッドの名前空間を取り込む必要があります。この例は結果を安定させるため不変カルチャの大文字変換を使用し、null・空文字はそのまま返すためnullableな戻り値です。charはUTF-16コード単位であり、複雑なUnicode、ロケール固有の変換、書記素を扱う場合は文字要素を考慮する必要があります。

## 3. テストと保守
通常文字列、大文字開始、空文字、nullをテストします。小さく明確な名前で責務を限定します。元の型を所有するなら一般のインスタンスメソッドの方が発見しやすい場合もあり、汎用的な拡張名前空間に重要な業務規則を隠さないようにします。
