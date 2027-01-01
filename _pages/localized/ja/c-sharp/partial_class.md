---
layout: single
lang: ja
locale: ja-JP
title: "C# partialクラス：型を複数ファイルに分割する"
excerpt: "複数ファイルを一つの型に結合する仕組みと、修正済みCar実例を解説します。"
description: "複数ファイルを一つの型に結合する仕組みと、修正済みCar実例を解説します。"
permalink: /ja/c-sharp/partial_class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-11-27
last_modified_at: 2027-01-01
---

## partialクラスとは
C# 2.0で導入されたpartialは一つの論理クラスを複数ファイルに宣言できる機能です。コンパイラが各部分を結合します。UIデザイナやソースジェネレータによる生成コードと手書きの拡張を分離し、生成ファイルを直接編集しない用途で特に有用です。

## 1. 長所と短所
大きな型を分割してソース管理の衝突を減らし、生成・手書きコードを分離できます。一方で自動的にカプセル化や設計品質が改善するわけではありません。各部分はprivateフィールドを共有し、多くのファイルにメソッドが分散すると可読性とデバッグ性が落ちます。責務を本当に分離できる場合は独立した型を検討します。

## 2. 条件
各宣言にpartialを付け、同じ名前、名前空間、型引数を使い、矛盾する宣言はエラーになります。多重クラス継承を実現する機能ではありません。通常のメソッドは任意の有効な戻り値型を使えます。partialメソッドには言語バージョン固有の規則がありますが、従来のpartial voidパターンはpartialクラス内の全メソッドの制限ではありません。

## 3. 修正済み3ファイル例
以下の各ファイルを同じプロジェクトに置きます（説明のため一つのコードブロックにまとめています）。1つ目は状態と出力、2つ目はプロパティを定義し、エントリーポイントではprivateフィールドでなく公開プロパティに代入します。
```csharp
// Car01.cs
using System;
partial class Car
{
    private string _name = "";
    private int _year;

    public void DisplayCarInfo()
        => Console.WriteLine($"Name : {_name} Year : {_year}");
}

// Car02.cs (same namespace)
partial class Car
{
    public string Name { get => _name; set => _name = value; }
    public int Year { get => _year; set => _year = value; }
}

// Program.cs
class Example
{
    static void Main()
    {
        var car = new Car { Name = "Volvo_XC90", Year = 2022 };
        car.DisplayCarInfo();
    }
}
```
出力はName : Volvo_XC90 Year : 2022です。

## 4. 確認
全部分を一緒にビルドし、リフレクションで1つの型であること、公開APIで期待通り動作することを確認します。名前空間とアクセスレベルを統一し、巨大なクラスを隠すためだけにpartialを使わないようにします。
