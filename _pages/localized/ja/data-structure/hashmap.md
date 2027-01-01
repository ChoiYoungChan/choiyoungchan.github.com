---
layout: single
lang: ja
locale: ja-JP
title: "ハッシュマップ：ハッシュ、衝突、C# Hashtableでのキー検索"
excerpt: "ハッシュ関数、衝突解消、ジェネリックDictionaryとの関係を解説します。"
description: "ハッシュ関数、衝突解消、ジェネリックDictionaryとの関係を解説します。"
permalink: /ja/data-structure/hashmap/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-23
last_modified_at: 2027-01-01
---

## ハッシュマップとは
ハッシュマップはキーをハッシュ値に変換し、バケット構造からキーと値を探します。等しいキーは同じハッシュ値を持つ必要がありますが、異なるキーの衝突は可能です。ハッシュだけでなく等価性を確認し、チェーン法、オープンアドレス法などの実装方式で衝突を解決します。

良好なハッシュ分布と負荷率で検索・追加・削除は平均O(1)ですが最悪まで定数とは限りません。キーは一意、値は重複可能です。キーのハッシュと等価性を安定させてください。

## 1. Dictionaryとの違い
![辞書とハッシュマップの元の比較図](https://github.com/user-attachments/assets/0f53f581-d572-4714-9673-4bb47cc47601)
Dictionaryは対応付けの抽象型、Hash Mapはハッシュを使う実装です。.NETの`Dictionary<TKey,TValue>`はハッシュ方式の汎用マップで、Hashtableは従来の非ジェネリックAPIです。[辞書型データ構造](https://choiyoungchan.github.io/data%20structure/dictionary/)も参照してください。

## 2. C#例
```csharp
using System;
using System.Collections;
using System.Collections.Generic;

var legacy = new Hashtable();
legacy.Add("Alice", 30);
legacy.Add("Bob", 25);
legacy.Add("Charlie", 35);
Console.WriteLine(legacy["Alice"]); // 30
legacy["Alice"] = 31;
legacy.Remove("Charlie");
foreach (DictionaryEntry row in legacy)
    Console.WriteLine($"{row.Key}: {row.Value}");
Console.WriteLine(legacy.Count); // 2

var modern = new Dictionary<string, int> { ["Alice"] = 31, ["Bob"] = 25 };
if (modern.TryGetValue("Alice", out int age))
    Console.WriteLine(age);
```
元のHashtable例では名前と年齢を保存し、Aliceを31に更新、Charlieを削除してCountは2です。汎用Dictionaryはキャストや値型の多くのボックス化を避けられるため、新規コードで通常優先します。双方とも外部仕様の整列順として扱いません。

## 3. トレードオフと応用
識別子、要求フィールド、ゲーム在庫、単語出現数、メモリ上のレコード検索で線形探索を回避できます。バケット・管理情報のメモリを消費し、衝突やリサイズが処理を遅くする場合があります。密な整数キーには配列、範囲検索や整列が必要なら順序付きマップが適する場合があります。

## 4. 検証
重複Add、値の置換、削除、欠落キー、カスタム等価性をテストします。ハッシュ値の衝突は同一オブジェクトを意味しません。安定したキーを使用し、不要なマップの参照を手放し、保持値が無制限に増えないようにします。現実的な負荷で検索遅延を測定します。
