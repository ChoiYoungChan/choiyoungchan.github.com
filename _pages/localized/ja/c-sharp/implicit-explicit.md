---
layout: single
lang: ja
locale: ja-JP
title: "C# implicitとexplicit：予測可能な変換演算子を設計する"
excerpt: "数値変換と、単位・通貨のユーザー定義変換を安全に設計する方法を解説します。"
description: "数値変換と、単位・通貨のユーザー定義変換を安全に設計する方法を解説します。"
permalink: /ja/c-sharp/implicit-explicit/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-02-16
last_modified_at: 2027-01-01
---

## 概要
C#のimplicit変換はキャスト式を必要としません。explicit変換にはキャスト構文が必要で、精度低下や失敗が起こる可能性があります。ユーザー定義変換演算子は業務型で利用できますが、予測できる動作を設計します。
![implicitとexplicitの元の変換比較図](https://github.com/user-attachments/assets/6f2016f7-63ee-4a3a-956d-a7b89c95b757)

## 1. 数値変換と業務型
```csharp
using System;
int x = 10;
double y = x; // implicit, exact for int values
double a = 9.7;
int b = (int)a; // explicit, truncates toward zero
Console.WriteLine($"{y}, {b}"); // 10, 9

Kilometer km = new(3);
Meter m = (Meter)km;
Console.WriteLine($"{m.Value} m"); // 3000 m

Dollar usd = new(10m);
Euro eur = usd.ConvertToEuro(0.9m);
Console.WriteLine($"{eur.Amount} EUR"); // 9.0 EUR, illustrative fixed rate

readonly record struct Kilometer(decimal Value)
{
    public static explicit operator Meter(Kilometer km)
        => new(checked(km.Value * 1000m));
}
readonly record struct Meter(decimal Value);

readonly record struct Dollar(decimal Amount)
{
    public Euro ConvertToEuro(decimal rate)
    {
        if (rate <= 0) throw new ArgumentOutOfRangeException(nameof(rate));
        return new Euro(Amount * rate);
    }
}
readonly record struct Euro(decimal Amount);
```
intはすべてdoubleで正確に表現でき、doubleからintへの明示変換は小数を0方向へ切り捨てます。ただし暗黙変換が常に情報損失なしとは限らず、longからfloatやdoubleは丸めの場合があります。必要に応じてcheckedでオーバーフローを検査します。

元の記事は1ドル=0.9ユーロの固定例とkmからmの変換を示しています。修正版の通貨処理はレートを明示的な引数にします。実際の換算ではレート、丸め、時刻が意味に影響するため暗黙変換にしません。このレートは説明用で現行価格ではありません。金額にはdecimalを使用します。

## 2. ユーザー定義変換
```csharp
readonly record struct Count(int Value)
{
    public static implicit operator long(Count count) => count.Value;
}
// In a method:
// Count count = new(10);
// long value = count; // 10
```
Countからlongへの変換は予測可能な拡張表現なのでimplicitです。最初の例のkmからmへのexplicitは単位変更を明確にします。正確かつ範囲内が保証できるなら単位変換を名前付きメソッドやimplicitとしても設計できます。数値自体が大きくなることだけがexplicitを要求する理由ではなく、宣言と失敗時の契約で決まります。
![implicitとexplicitの元の変換比較図](https://github.com/user-attachments/assets/1e95557b-f356-4a58-af64-23b7af7189e3)

## 3. 設計と検証
I/O、可変なグローバル設定、丸め、通常入力での例外を伴う暗黙変換は避けます。意味の違いや損失の可能性を明示するなら明示変換が適します。0、負値・不正値、数値境界、オーバーフロー、往復変換の精度をテストします。複雑な換算規則は名前付きメソッドの方が明確な場合があります。
