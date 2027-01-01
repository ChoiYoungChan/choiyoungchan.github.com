---
layout: single
lang: ja
locale: ja-JP
title: "辞書型データ構造：キーと値のマップ、検索時の選択基準"
excerpt: "辞書という抽象型とハッシュ実装の違い、C#での使い方を説明します。"
description: "辞書という抽象型とハッシュ実装の違い、C#での使い方を説明します。"
permalink: /ja/data-structure/dictionary/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-23
last_modified_at: 2027-01-01
---

## 辞書とは
辞書（map、連想配列）は一意のキーと値を対応付けます。単一の物理構造ではなく検索の抽象型です。ハッシュ表なら平均O(1)、平衡木なら順序付き列挙とO(log n)の操作を提供します。値は対応する任意の型を使えますが、キーは安定した等価性・ハッシュ規則を必要とします。例えばPythonのlistやdictは値にできますが、その可変型は通常ハッシュ可能なキーにはできません。

## 1. DictionaryとHash Map
![辞書とハッシュマップの元の比較図](https://github.com/user-attachments/assets/558ce886-741b-447b-9df6-6b87152dacdd)
Hash Mapは辞書の一つの実装方式です。Pythonのdictはハッシュ方式で、Python 3.7以降は挿入順を保証します。一方、木の順序付きマップはキーの比較規則で整列します。C#のDictionaryはハッシュ方式ですが、列挙順を文書化された保証として使わないようにします。[Hash Mapの記事](https://choiyoungchan.github.io/data%20structure/hashmap/)も参照してください。

## 2. C#の例
```csharp
using System;
using System.Collections.Generic;

var ages = new Dictionary<string, int>
{
    ["Alice"] = 30,
    ["Bob"] = 25,
    ["Charlie"] = 35
};
Console.WriteLine(ages["Alice"]); // 30
Console.WriteLine(ages.ContainsKey("Bob")); // True
Console.WriteLine(ages.ContainsValue(25)); // True
ages["Alice"] = 31;
ages.Remove("Charlie");
foreach (var pair in ages)
    Console.WriteLine($"{pair.Key}: {pair.Value}");
Console.WriteLine(ages.Count); // 2
if (!ages.TryGetValue("Missing", out _))
    Console.WriteLine("Not found");
```
Alice、Bob、Charlieの年齢を格納し、Aliceを更新してCharlieを削除するのでCountは2です。不在キーも明示的に処理しています。Addで重複キーを追加すると例外、インデクサ代入は値の置換です。

## 3. 長所とトレードオフ
キー検索は一般に線形探索より速く、構造化レコード、Web要求、ゲームアイテム、DBレコード表現、単語頻度に便利です。衝突やサイズ変更は時間に影響し、密な配列よりメモリを消費する場合があります。ライブラリ内部でチェーン法や探索法などを使って衝突を処理します。衝突率はキー範囲だけでなくハッシュ分布と負荷に依存します。

## 4. 検証
安定キー、削除、重複キー、異なる値をテストします。表示順が必要なら明示的に整列します。管理言語では不要な参照を手放し、到達不能辞書はGCに回収されます。現実的な格納率で検索遅延と使用メモリを測定します。
