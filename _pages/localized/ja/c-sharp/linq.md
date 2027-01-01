---
layout: single
lang: ja
locale: ja-JP
title: "C# LINQガイド：フィルタ、射影、集合演算、ページ取得"
excerpt: "クエリ構文と主な演算子を実行例で学び、遅延実行の落とし穴も解説します。"
description: "クエリ構文と主な演算子を実行例で学び、遅延実行の落とし穴も解説します。"
permalink: /ja/c-sharp/linq/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-02-17
last_modified_at: 2027-01-01
---

## 概要
LINQ（Language Integrated Query）はコレクション、DB、XMLへ一貫したC#のクエリ構文を提供します。フィルタ、変換、整列、グループ化、集合演算が可能です。コンパイル時の型検査に加え、SQLに似たクエリ構文とメソッドチェーンがあります。可読性を改善しますが、複雑なクエリが常に高効率とは限りません。

## 1. クエリ構文とメソッド構文
System.Linqを取り込み、データ源を準備してクエリを書きます。偶数フィルタはどちらの形式でも表現でき、クエリ構文は関連メソッド呼び出しに変換されます。以下は元の記事の演算子を含み、SkipWhileの例を修正したものです。
```csharp
using System;
using System.Linq;

int[] numbers = { 1,2,3,4,5,6,7,8,9,10 };
var method = numbers.Where(n => n % 2 == 0).OrderBy(n => n);
var query = from n in numbers where n % 2 == 0 orderby n select n;

Console.WriteLine(string.Join(", ", method)); // 2,4,6,8,10
Console.WriteLine(string.Join(", ", query));
Console.WriteLine(string.Join(", ", numbers.Select(n => n*n)));
foreach (var group in numbers.GroupBy(n => n % 2))
    Console.WriteLine($"{group.Key}: {string.Join(",", group)}");

Console.WriteLine(numbers.FirstOrDefault(n => n > 10)); // 0
Console.WriteLine(numbers.Reverse().First()); // 10
Console.WriteLine(string.Join(",", new[]{1,1,2}.Distinct())); // 1,2
Console.WriteLine(string.Join(",", new[]{1,2,3}.Except(new[]{2,3,4}))); // 1
Console.WriteLine(string.Join(",", new[]{1,2,3}.Intersect(new[]{2,3,4}))); // 2,3
Console.WriteLine(string.Join(",", new[]{1,2,3}.Union(new[]{2,3,4}))); // 1,2,3,4
Console.WriteLine(numbers.All(x => x > 0)); // True
Console.WriteLine(numbers.Any(x => x > 3)); // True
Console.WriteLine(numbers.Contains(3)); // True

var items = new[] { new Item(3, "banana"), new Item(5, "cat") };
Console.WriteLine(items.Contains(new Item(3, "banana"))); // True
foreach (var item in items.Select(x => new {x.Name, CodeAdd = x.Code+1}))
    Console.WriteLine(item);

var mix = new[]{10,20}.SelectMany(n => new[]{"cat","dog","donkey"},
    (number, animal) => new {number, animal});
foreach (var row in mix) Console.WriteLine(row);

Console.WriteLine(string.Join(",", numbers.Skip(2).Take(2))); // 3,4
Console.WriteLine(string.Join(",", numbers.SkipWhile(n => n < 3))); // 3..10
Console.WriteLine(string.Join(",", numbers.TakeWhile(n => n < 3))); // 1,2

record Item(int Code, string Name);
```

## 2. 演算子一覧
| 演算子 | 用途 |
|---|---|
| from / Where | データ源、条件選択 |
| Select | 射影、匿名型への変換 |
| OrderBy / GroupBy | 並べ替え、グループ分け |
| FirstOrDefault | 最初の一致または既定値 |
| Reverse / Distinct | 逆順、重複除去 |
| Except / Intersect / Union | 差集合、積集合、和集合 |
| Any / All / Contains | 存在、全件条件、包含 |
| SelectMany | 射影した列を平坦化、組合せ生成 |
| Skip / Take | 先頭から指定数を飛ばす・取得 |
| SkipWhile / TakeWhile | 先頭から条件が成立する間だけ飛ばす・取得 |

等価比較は既定比較器または指定した比較器を使います。例のrecord Itemは値ベースの等価性を持ち、一般のクラスでは適切なIEqualityComparerを渡せます。SkipWhileは最初にfalseになった後は再びtrueでも飛ばさず、TakeWhileも最初のfalseで完全に止まります。

## 3. 注意点
多くの演算子は遅延実行されます。ToListやToArrayは即座に具体化しますがメモリを確保します。複数列挙で計算・DB要求が繰り返される場合があります。IQueryableの対応演算はリモートクエリに変換されるため、生成SQLを確認します。nullはデータ境界で検証します。FirstOrDefaultの0などの既定値が通常の値でもあり得る場合は不在を明確に区別します。

## 4. 検証
空入力（Allはtrue）、重複レコード、可変なデータ源、一致しないフィルタをテストします。現実的なデータ量で時間、メモリ、リモート要求数を測定します。
