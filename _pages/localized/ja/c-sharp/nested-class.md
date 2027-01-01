---
layout: single
lang: ja
locale: ja-JP
title: "C#入れ子クラス：実装詳細のグループ化とアクセス制御"
excerpt: "公開・非公開の入れ子型と外側オブジェクトへのアクセスを理解します。"
description: "公開・非公開の入れ子型と外側オブジェクトへのアクセスを理解します。"
permalink: /ja/c-sharp/nested-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-22
last_modified_at: 2027-01-01
---

## 概要
入れ子クラスは別の型の内側に宣言します。関係の深い型を論理的にまとめ、公開範囲を制限できます。所有型の中だけで意味を持つ列挙子やフォーマッタなどに適しています。責務が異なるサービスの分割を置き換えるものではありません。

## 1. 宣言とアクセス
```csharp
using System;

public class OuterClass
{
    private readonly string label = "Outer";

    public void ShowText()
        => Console.WriteLine("Test Inner Class by OuterClass");

    public class InnerClass
    {
        public void ShowText()
            => Console.WriteLine("Test Inner Class by InnerClass");
    }

    private sealed class Formatter
    {
        public string Format(OuterClass owner) => owner.label;
    }

    public string FormatLabel() => new Formatter().Format(this);
}

class Program
{
    static void Main()
    {
        var outer = new OuterClass();
        outer.ShowText();
        var inner = new OuterClass.InnerClass();
        inner.ShowText();
        Console.WriteLine(outer.FormatLabel());
    }
}
```
出力はTest Inner Class by OuterClass、Test Inner Class by InnerClass、Outerです。publicな入れ子型はOuterClass.InnerClassとして参照でき、生成時に外側インスタンスは必須ではありません。privateなFormatterはOuterClassの外部から直接生成できません。入れ子型は外側型のprivateメンバにアクセスできますが、インスタンスメンバには明示的な外側インスタンスが必要です。

## 2. 可視性と保守性
publicな入れ子型はAPIの一部です。実装詳細ならprivateを選び、所有型の公開メソッドからテストします。無関係なヘルパーを入れ子にすると発見しにくくなり、不要な依存を生む場合があります。C#では外側オブジェクトへの暗黙のthisが存在するわけではありません。[C++の入れ子クラス](https://choiyoungchan.github.io/cpp/nested-class/)も参照してください。
