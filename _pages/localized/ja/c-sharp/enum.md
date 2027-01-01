---
layout: single
lang: ja
locale: ja-JP
title: "C# enumの使い方：列挙型、switch、Flags"
excerpt: "列挙型で状態やオプションを表現し、値検証とFlagsの組み合わせを学びます。"
description: "列挙型で状態やオプションを表現し、値検証とFlagsの組み合わせを学びます。"
permalink: /ja/c-sharp/enum/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-10-05
last_modified_at: 2027-01-01
---

## 概要
enumは整数定数に名前を付ける型です。曜日、色、ゲーム状態、接続状態、エラーコードなどをマジックナンバーより明確に表現できます。既定の基になる型はintで、明示指定しなければ0から順に増加します。他の整数型も指定できます。型安全な比較と意味のある名前を利用できます。

## 1. 状態、switch、メソッド引数
```csharp
using System;

var today = Day.Wednesday;
if (today == Day.Sunday || today == Day.Saturday)
    Console.WriteLine("Weekend");

static string Describe(Color color) => color switch
{
    Color.Red => "Red",
    Color.Green => "Green",
    Color.Blue => "Blue",
    _ => "Unknown color"
};

static string DrawShape(Shape shape) => shape switch
{
    Shape.Circle => "Draw circle",
    Shape.Rectangle => "Draw rectangle",
    Shape.Triangle => "Draw triangle",
    _ => "Unknown shape"
};

Console.WriteLine(Describe(Color.Green)); // Green
Console.WriteLine(DrawShape(Shape.Circle)); // Draw circle

enum Day { Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday }
enum Color { Red, Green, Blue }
enum Shape { Circle, Rectangle, Triangle }
```
文字列と異なり、enum引数は想定する値の範囲を表し、名前の誤記をコンパイル時に検出できます。default分岐は重要です。整数からのキャストによって名前のない値も生成できるため、通常のenumでは外部入力をEnum.IsDefinedなどで検証します。enum宣言だけで実行時の任意値を排除できるわけではありません。

## 2. 複数の独立オプション
```csharp
[Flags]
enum Permission
{
    None = 0,
    Read = 1,
    Write = 2,
    Execute = 4
}

// In a method:
Permission access = Permission.Read | Permission.Write;
bool canWrite = (access & Permission.Write) == Permission.Write;
```
0以外を各1ビットに割り当て、ビットORで結合、ANDで確認します。None=0を定義します。Flagsでは組み合わせに名前がない場合も有効なので、許容ビットのマスクで検証します。

## 3. 保守性
enumは状態、オプション、エラー分類を明確にします。理解しやすい名前を用い、シリアライズされる値は明示的に整数を割り当てます。数値を保存している既存利用者がいるならメンバ順序の変更は避けてください。定義値と不明な整数キャストをテストします。相互排他的な状態にはFlagsを使わないようにします。
