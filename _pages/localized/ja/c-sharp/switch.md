---
layout: single
lang: ja
locale: ja-JP
title: "C# switch文とswitch式：パターンマッチとフォールスルー"
excerpt: "case、goto case、型パターン、when、網羅的なswitch式を実例で学びます。"
description: "case、goto case、型パターン、when、網羅的なswitch式を実例で学びます。"
permalink: /ja/c-sharp/switch/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-25
last_modified_at: 2027-01-01
---

## switchによる分岐
switch文は式に従って分岐します。C/C++ではbreakなどがなければ次のcaseへ継続するフォールスルーが起こります。C#は非空のcaseからの暗黙のフォールスルーを禁止します。空のcaseラベルの共有やgoto case、goto defaultによる明示的移動は可能です。

## 1. 文・パターン・式
```csharp
using System;

int flag = 2;
switch (flag)
{
    case 1: Console.WriteLine("Function1"); break;
    case 2: Console.WriteLine("Function2"); break;
    default: Console.WriteLine("Function3"); break;
}

switch (1)
{
    case 1: Console.WriteLine("One"); goto case 2;
    case 2: Console.WriteLine("Two"); goto default;
    default: Console.WriteLine("Default"); break;
}

object data = 5;
switch (data)
{
    case "Test": Console.WriteLine("Test string"); break;
    case 3.14: Console.WriteLine("Specific double"); break;
    case DateTime dt: Console.WriteLine(dt); break;
    case int i when i > 10: Console.WriteLine($"{i} > 10"); break;
    case int i: Console.WriteLine($"{i} <= 10"); break;
    case string s: Console.WriteLine(s); break;
    case double d: Console.WriteLine(d); break;
    default: Console.WriteLine("No Match"); break;
}

static string GetDay(DayOfWeek day) => day switch
{
    DayOfWeek.Monday => "Monday",
    DayOfWeek.Tuesday => "Tuesday",
    DayOfWeek.Wednesday => "Wednesday",
    DayOfWeek.Thursday => "Thursday",
    DayOfWeek.Friday => "Friday",
    DayOfWeek.Saturday or DayOfWeek.Sunday => "Weekend",
    _ => throw new ArgumentOutOfRangeException(nameof(day))
};

Console.WriteLine(GetDay(DayOfWeek.Sunday)); // Weekend
```
最初はFunction2を出力します。2番目は明示的な移動でOne、Two、Defaultを表示します。C++でcase 2、case 3、case 4、defaultの間にbreakがなければ2、3、4、5が続けて表示される可能性があります。意図しないbreakの欠落に注意します。

## 2. C#のパターンマッチ
C# 7以降は定数だけでなくオブジェクトの型にマッチし、変数を取り出せます。whenガードで条件を追加します。詳細なパターンを広いパターンより先に配置しないと到達不能caseになります。例は文字列・doubleの定数、DateTime、ガード付きintを扱い、5 <= 10を出力します。nullが存在し得るなら明示的に処理します。

## 3. switch式
C# 8で追加されたswitch式では入力をswitchの前に置き、パターン => 値で各分岐を記述し、_で不一致を扱います。C# 9のorパターンで週末をまとめられます。未定義のenum値を週末と誤認しないよう、既定では例外を送出します。曜日名を個別に返すなら土日を別々の分岐にします。例のように式形式メソッドも利用できます。

## 4. 検証
全分岐、既定値、ガード境界の10と11をテストします。簡潔な値対応表ならswitch式、複数処理の制御ならswitch文が適しています。
