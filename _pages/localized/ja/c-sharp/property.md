---
layout: single
lang: ja
locale: ja-JP
title: "C#プロパティ：アクセサ、入力検証、自動実装"
excerpt: "フィールドのカプセル化、代入検証、読み取り専用の計算プロパティを解説します。"
description: "フィールドのカプセル化、代入検証、読み取り専用の計算プロパティを解説します。"
permalink: /ja/c-sharp/property/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01
---

## プロパティとは
C#のプロパティはフィールドのような構文で利用しつつ、アクセサによる処理を実行します。クラス・構造体・インターフェイスで検証、計算値、カプセル化を実現できます。getは読み取り時、setは書き込み時に実行され、暗黙の引数valueを受け取ります。読み取り専用はgetのみ、書き込み専用も可能ですが利用者が混乱しやすいため一般的ではありません。

## 1. アクセサの定義
アクセスレベル、型、名前、アクセサを宣言します。公開プロパティにはPascalCaseを使うのが慣例です。不変条件のためバッキングフィールドはprivateにします。次の例では名前と年齢を検証し、自己紹介を計算します。不正入力をログだけで済ませず明確な例外を返します。
```csharp
using System;

public class Person
{
    private string name = "Unknown";
    private int age;

    public string Name
    {
        get => name;
        set
        {
            if (string.IsNullOrWhiteSpace(value))
                throw new ArgumentException("Name cannot be empty.", nameof(value));
            name = value;
        }
    }

    public int Age
    {
        get => age;
        set
        {
            if (value < 0) throw new ArgumentOutOfRangeException(nameof(value));
            age = value;
        }
    }

    public string Introduction => $"My name is {Name}, and I am {Age}.";
    public string Id { get; init; } = Guid.NewGuid().ToString();
}

public class Program
{
    static void Main()
    {
        var person = new Person { Name = "Hong Gil-dong", Age = 30 };
        Console.WriteLine(person.Name);
        Console.WriteLine(person.Age);
        Console.WriteLine(person.Introduction);
        try { person.Name = ""; } catch (ArgumentException e) { Console.WriteLine(e.Message); }
        try { person.Age = -5; } catch (ArgumentException e) { Console.WriteLine(e.Message); }
    }
}
```
正常なHong Gil-dong、30、自己紹介が表示され、不正な代入後も以前の有効値が残ります。

## 2. 自動実装プロパティ
C# 3からpublic string Name { get; set; }のように宣言でき、コンパイラがバッキングフィールドとアクセサを生成します。追加処理のない値に適します。private setで更新を制限し、initで構築・オブジェクト初期化中だけ代入を許可できます。本例ではIdにinitを使用します。

## 3. プロパティとメソッド
プロパティは軽量な値のように動作させ、高価な副作用を生じさせないようにします。I/O、高コスト計算、状態変更はメソッドの方が意図を表します。WPFやWinFormsのデータバインディングでは変更通知にINotifyPropertyChangedが必要な場合があり、自動プロパティだけでは通知されません。

## 4. 検証
有効・無効な代入、get、自己紹介の計算、init専用メンバの再代入禁止を確認します。生成時に必須の業務制約ならあとからのプロパティ代入より検証付きコンストラクタも検討してください。
