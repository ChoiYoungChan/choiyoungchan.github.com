---
layout: single
lang: ja
locale: ja-JP
title: "C#のタプル：TupleとValueTupleで複数の値を返す"
excerpt: "従来のSystem.Tupleと新しいタプル構文を比較し、コレクションの例で学びます。"
description: "従来のSystem.Tupleと新しいタプル構文を比較し、コレクションの例で学びます。"
permalink: /ja/c-sharp/tuple/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-04-05
last_modified_at: 2027-01-01
---

## タプルとは
タプルは異なる型を含む複数値を、専用の型を毎回定義せずにまとめます。C# 7では従来のSystem.Tupleクラスに加えて値タプル構文が導入されました。out引数（asyncメソッドでは不可）、専用クラス・構造体、dynamicによる匿名オブジェクトも複数値の受け渡し方法です。dynamicは静的型検査を避けるため、業務データには名前付きrecordやクラスが適する場合もあります。

## 1. リストでタプルを保持する
従来の`List<Tuple<int,string,string>`>は参照オブジェクトにItem1、Item2、Item3を保持します。値タプルは要素名や分解代入を利用できます。以下の2方式は元の例と同じ4行を生成します。
```csharp
using System;
using System.Collections.Generic;

var legacy = new List<Tuple<int, string, string>>();
for (int i = 1; i <= 4; i++)
    legacy.Add(Tuple.Create(i, $"result{i}.Title", $"result{i}.Text"));
foreach (var row in legacy)
    Console.WriteLine($"{row.Item1} : {row.Item2} : {row.Item3}");

var modern = new List<(int Id, string Title, string Text)>();
for (int i = 1; i <= 4; i++)
    modern.Add((i, $"result{i}.Title", $"result{i}.Text"));

foreach (var (id, title, text) in modern)
    Console.WriteLine($"{id} : {title} : {text}");
```
![タプルリストのコンソール出力](https://user-images.githubusercontent.com/40765022/161709496-5f458e90-5f68-4c8a-9da5-2787ce7d5aff.png)
1 : result1.Title : result1.Textから4行目まで表示されます。画像は従来方式の出力です。

## 2. 複数値を返す
```csharp
static (int Min, int Max) Bounds(int a, int b)
    => (Math.Min(a, b), Math.Max(a, b));

// In the calling method:
var (min, max) = Bounds(8, 3);
Console.WriteLine($"{min}, {max}"); // 3, 8
```
名前またはItemNで各要素を参照でき、分解代入でローカル変数に取り出せます。ValueTupleは値型、System.Tupleは参照型です。コピー、ボックス化、割り当ての状況で性能は変わるため常にタプルが高速とは限りません。

## 3. 適切な契約を選ぶ
小さなローカル結果にはタプル、Tryメソッドにはout、長期的な公開APIや業務ルールには名前付きモデルを使います。asyncメソッドはoutではなく`Task<(int, string)>`を返せます。要素が同じ型なら位置の取り違えを避け、各要素のテストを行います。
