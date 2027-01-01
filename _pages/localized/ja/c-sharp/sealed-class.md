---
layout: single
lang: ja
locale: ja-JP
title: "C# sealedクラスとsealed override：継承制約の設計"
excerpt: "派生型や再オーバーライドを禁止しつつ、多態性を保つ方法を解説します。"
description: "派生型や再オーバーライドを禁止しつつ、多態性を保つ方法を解説します。"
permalink: /ja/c-sharp/sealed-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-01-10
last_modified_at: 2027-01-01
---

## sealedとは
sealedクラスは継承階層の末端型です。インスタンスを生成できますが、他のクラスから派生できません。抽象クラスは直接インスタンス化できず、抽象・具象メンバを持てます。sealedクラスは新規virtualやabstractメンバを宣言できませんが、基底型からvirtualメンバを継承・オーバーライドできます。

## 1. クラスとオーバーライドを封印する
```csharp
using System;

sealed class Rectangle
{
    private readonly int length;
    private readonly int width;
    public Rectangle(int l, int w)
    {
        if (l < 0 || w < 0) throw new ArgumentOutOfRangeException();
        length = l;
        width = w;
    }
    public int GetArea() => checked(length * width);
}

class Base
{
    public virtual string Describe() => "Base";
}
class Middle : Base
{
    public sealed override string Describe() => "Middle";
}
class Final : Middle { }

// In Main:
// Console.WriteLine(new Rectangle(4, 5).GetArea()); // 20
// Base item = new Final(); Console.WriteLine(item.Describe()); // Middle
```
Rectangleは派生を禁止し通常メソッドを提供します。負の寸法と乗算オーバーフローを検査します。元の4×5例の結果は20です。Middle自体はsealedではなくDescribeのオーバーライドだけがsealedです。Finalは派生できますがDescribeを再オーバーライドできません。プロパティでも同様です。通常の非virtualメンバでなく、overrideにsealedを組み合わせます。

## 2. 設計と検証
不変条件や拡張境界を明確にする場合にsealedを検討し、単に継承をまだ使っていないからという理由で適用しないようにします。動作差し替えにはインターフェイスや合成も適しています。Main例が20とMiddleを出力し、Rectangle派生やsealedメンバの再定義がコンパイルエラーになることを確認します。実行時の最適化の可能性は実装依存であり、主目的にしません。
