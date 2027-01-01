---
layout: single
lang: ja
locale: ja-JP
title: "C# readonlyとconst：初期化、実行時値、参照の不変性"
excerpt: "インスタンスreadonly、static readonly、構造体、コンパイル時定数を比較します。"
description: "インスタンスreadonly、static readonly、構造体、コンパイル時定数を比較します。"
permalink: /ja/c-sharp/readonly/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-04-05
last_modified_at: 2027-01-01
---

## readonlyとは
readonlyフィールドは宣言時または定義型のコンストラクタで代入できます。constと異なり実行時に求めた値でも構いません。必ず一度だけ明示代入するという制約ではなく、既定値のままの場合や許可されたコンストラクタ内の複数代入も可能です。構築後の再代入は禁止されます。

## 1. constとの違い
| readonly | const |
|---|---|
| 時刻や画面サイズなど実行時の値 | コンパイル時定数式 |
| インスタンス固有または明示static | フィールドは暗黙static |
| 参照は構築後に変更できない | 定数式で許可される型・値に限る |
| 通常フィールドから値を取得 | 利用側アセンブリに値が埋め込まれ得る |

起動時に決定する画面解像度はreadonlyの適例です。ライブラリの公開constを変更すると、旧値が利用側に埋め込まれているため再コンパイルが必要になる場合があります。

## 2. 宣言、コンストラクタ、static、構造体の例
```csharp
using System;

public class MyClass
{
    public readonly int Number = 10;
    public readonly string Text;
    public static readonly DateTime StartTime = DateTime.UtcNow;
    public const int MaxUsers = 100;

    public MyClass(string text) => Text = text;
}

public readonly struct Coordinates
{
    public readonly int X;
    public readonly int Y;

    public Coordinates(int x, int y) { X = x; Y = y; }
}

public class Circle
{
    public const double Pi = Math.PI;
    public double GetArea(double radius) => Pi * radius * radius;
}

// In Main:
// var item = new MyClass("Hello, world!");
// Console.WriteLine(item.Number); // 10
// Console.WriteLine(item.Text); // Hello, world!
// Console.WriteLine(MyClass.StartTime);
// Console.WriteLine(new Circle().GetArea(5)); // about 78.539816
```
Numberは宣言時、Textはコンストラクタで初期化されます。StartTimeは型の初期化時であり、必ずしもプロセス起動時ではありません。Coordinatesはreadonly struct、Circleはコンパイル時定数を使います。元の半径5の面積は約78.54です。

## 3. readonlyは深い不変性ではない
readonly `List<int>`フィールドは参照変更を防いでも、参照先のAddは可能です。内容も不変にするならイミュータブルコレクションや防御的コピーを使います。readonly structもインスタンス状態の変更を制限するもので、参照先オブジェクト全般を不変にはしません。

## 4. テスト
構築外での代入がコンパイルエラーになること、異なるコンストラクタ値、公開APIから意図した不変データが変更されないことを確認します。[Unityのconstとreadonly](https://choiyoungchan.github.io/unity%20code/unity-const-readonly/)も参照してください。
