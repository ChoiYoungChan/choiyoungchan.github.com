---
layout: single
lang: ja
locale: ja-JP
title: "C# record と class：値の等価性と with の浅いコピーの落とし穴"
excerpt: "record の値等価性、with の浅いコピー、可変リストと不変モデルの設計を学びます。"
description: "record の値等価性、with の浅いコピー、可変リストと不変モデルの設計を学びます。"
permalink: /ja/c-sharp/csharp-record-equality-with-shallow-copy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:40:09 +0900
last_modified_at: 2027-01-01 14:03:55 +0900
---

## 同じ値を持つ二つのオブジェクトを比較する

一般的な C# の class は別途等価性を実装しなければ参照同一性に基づきます。DTO のように内部の値を比較したい場合は record を検討できます。record class は既定で値に基づく等価性と with 式を提供します。

```csharp
public record Product(string Sku, decimal Price);

var a = new Product("P-1", 100m);
var b = new Product("P-1", 100m);

if (a != b) throw new Exception("Expected value equality");
if (ReferenceEquals(a, b))
    throw new Exception("Distinct instances expected");

var discounted = a with { Price = 90m };
if (a.Price != 100m || discounted.Price != 90m)
    throw new Exception("Unexpected price");
```

位置指定 record は init 専用プロパティを生成し、変更された値を新しいオブジェクトで表します。明示的に set 可能なプロパティを追加することもできるため、record 自体があらゆる変更を禁止するわけではありません。

## 1. with 式の浅いコピー

```csharp
public record Basket(string Id, List<string> Items);

// 別のメソッドまたはトップレベルコードで実行
var original = new Basket("B-1", new List<string> { "A" });
var copy = original with { Id = "B-2" };

copy.Items.Add("B");
if (original.Items.Count != 2)
    throw new Exception("Expected shared list reference");
```

with の既定のコピーは参照型フィールドの先のオブジェクトをすべて複製する深いコピーではありません。値を維持したい場合は不変コレクションを使うか、変更されるコレクションを明示的に複製します。

List<T> などは既定で参照同一性を比較します。異なるリストに同じ要素が入っても record の比較結果が異なる場合があります。リストの内容全体の等価性が必要なら独自の比較ポリシーを実装します。

## 2. Dictionary と Set のキー

record を Dictionary のキーにする場合は、値のハッシュコードと等価性に関与するメンバーの変化に注意します。キー挿入後にハッシュ値が変わると検索できなくなる可能性があります。識別子はできる限り不変値でモデル化しましょう。

```csharp
public readonly record struct ProductKey(string SellerId, string Sku);
```

不変文字列の識別子の組として利用できます。ただし値型の既定値が有効な識別子とは限らないため、外部入力の境界で空文字列などを確認します。

## 3. 選択基準

- データスナップショットと値オブジェクト：record を検討。
- アイデンティティとライフサイクルを持つエンティティ：class とドメイン ID の契約。
- 小さく不変の値型：readonly record struct を検討。
- 複数項目の複雑な内容比較：実際の Equals 契約を確認。

record の便利な機能を使っても業務の不変条件、DB 上の等価性、シリアライズスキーマが自動で定義されるわけではありません。

## 4. テスト

同じフィールド値、可変参照を含むオブジェクト、with の適用後に原本が不変か、新しく生成した等しいキーで Dictionary を検索できるかを検証します。各例の型宣言と実行コードはテストプロジェクトや適切なメソッドに分けて配置してください。

## 参考資料

- [Microsoft Learn: Records (C#)](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/records)
- [Microsoft Learn: with expression](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/with-expression)
