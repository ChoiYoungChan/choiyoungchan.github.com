---
layout: single
lang: ja
locale: ja-JP
title: "C# Dictionary<TKey,TValue>：キーと値の追加・検索・列挙"
excerpt: "Add、TryGetValue、Keys、Valuesと検索計算量を実例で説明します。"
description: "Add、TryGetValue、Keys、Valuesと検索計算量を実例で説明します。"
permalink: /ja/c-sharp/dictionary/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-10
last_modified_at: 2027-01-01
---

## Dictionaryとは
辞書は一意のキーと値を対応させる連想配列です。Listは整数の位置で参照しますが、DictionaryはIDや文字列などキーで参照します。値の重複は可能ですがキーは重複できません。連続位置ではなく業務上の識別子で検索する用途に適します。

## 1. 宣言と初期化
明示型`Dictionary<int,string>`、型推論new()、varとnew `Dictionary<int,string>`()を利用できます。コレクション初期化子なら初期のキーと値を指定できます。Addはキー重複で例外、インデクサ代入は追加または置換です。

## 2. 追加・列挙・検索
```csharp
using System;
using System.Collections.Generic;

var animals = new Dictionary<int, string>
{
    { 1, "Dog" }, { 2, "Honey Badger" }
};
animals.Add(3, "Cat");

foreach (KeyValuePair<int, string> row in animals)
    Console.WriteLine($"[{row.Key} : {row.Value}]");
foreach (int key in animals.Keys)
    Console.WriteLine(key);
foreach (string value in animals.Values)
    Console.WriteLine(value);

Console.WriteLine(animals.ContainsKey(1)); // True
Console.WriteLine(animals.ContainsValue("Dog")); // True
if (animals.TryGetValue(1, out string? animal))
    Console.WriteLine(animal); // Dog

animals[3] = "Tiger"; // updates existing key
Console.WriteLine(animals.TryAdd(3, "Cat")); // False
```
元の例と同じ3種類の動物を使用します。KeyValuePairでキーと値を取得し、KeysとValuesで個別に列挙できます。ContainsKeyはキー、ContainsValueは値の存在確認、TryGetValueは不在時に例外を発生させず取得と存在判定を行います。

## 3. 性能と正しさ
通常のキー検索は平均O(1)ですが、ContainsValueはO(n)走査です。列挙順は順序保証として使わず、安定表示には明示ソートを行います。文字列キーの大小文字を無視するなら業務仕様に応じてStringComparer.OrdinalIgnoreCaseを指定します。キーのハッシュ・等価性は安定している必要があり、可変キーの等価性フィールドを変更すると検索できなくなる場合があります。

## 4. 境界検証
不在キー、Add重複、置換、削除、値の重複を確認します。ContainsKey後の再検索はTryGetValueで省ける場合があります。通常のDictionaryを並列変更してはいけません。適切な同期やConcurrentDictionaryの原子的操作を検討します。
