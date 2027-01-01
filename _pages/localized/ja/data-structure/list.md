---
layout: single
lang: ja
locale: ja-JP
title: "C# List<T>：動的配列、容量、追加・削除・検索"
excerpt: "動的配列の計算量と、アイテム一覧へのList<T>の利用を解説します。"
description: "動的配列の計算量と、アイテム一覧へのList<T>の利用を解説します。"
permalink: /ja/data-structure/list/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-23
last_modified_at: 2027-01-01
---

## 概要
リストは順序付きの列を表す抽象型です。C#の`List<T>`は具体的に動的配列で、内部のスロットが連続し、添字検索O(1)、必要に応じた自動拡張を提供します。Countは実際の件数、Capacityは確保済みの枠です。Clearや削除後に容量が自動で縮むとは限りません。

## 1. 長所と制約
末尾追加は便利で償却O(1)ですが、拡張時にO(n)の割り当て・コピーが発生します。中間のInsertとRemoveAtは後続要素を移動するためO(n)です。動的容量でも移動はなくなりません。未整列値の検索はO(n)、添字アクセスはO(1)です。

想定件数が分かる場合は初期CapacityやEnsureCapacityで拡張回数を減らせます。過大容量はメモリを浪費し、単に大規模だから連結リストにすれば高速になるとは限りません。探索・局所性の違いがあります。

## 2. C#の例
```csharp
using System;
using System.Collections.Generic;

var list = new List<int>(4);
list.Add(10); list.Add(20); list.Add(30);
list.Insert(1, 15); // 10,15,20,30
list.RemoveAt(2); // 10,15,30
bool removed = list.Remove(20); // False
int found = list.Find(x => x > 10); // 15
Console.WriteLine(found);
foreach (int number in list) Console.WriteLine(number);
Console.WriteLine(list.Count); // 3
list.Clear();

var items = new List<Item>
{
    new("Health Potion", 100), new("Elixir of Steel", 200)
};
Item? item = items.Find(i => i.Name == "Health Potion");
if (item is not null) items.Remove(item);
Console.WriteLine(items.Count); // 1

record Item(string Name, int Value);
```
元の10,20,30の列を維持します。挿入後のRemoveAt(2)ですでに20を消しているためRemove(20)はfalseです。Find(x > 10)は15を返し、Clearで全要素を削除します。ゲーム例では薬アイテムを格納し名前で検索、不在を確認してから削除します。

## 3. 用途とテスト
学生・商品、ゲームオブジェクト、Webレスポンスの一覧、データ分析に適します。固定長には配列、FIFOにはキュー、キー検索には辞書を検討します。空、Count位置への挿入、不正添字、重複、不一致Findを検証します。値型のFindが返す既定値0は実在値と区別できないので、必要なら不在時-1を返すFindIndexを使用します。foreach中の変更を避け、並行利用の所有者を明確にします。
