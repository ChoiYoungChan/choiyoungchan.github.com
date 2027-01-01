---
layout: single
lang: ja
locale: ja-JP
title: "C# Obsolete属性：既存APIを段階的に廃止する"
excerpt: "警告とコンパイルエラーを使い分け、代替手段と互換性テストを用意します。"
description: "警告とコンパイルエラーを使い分け、代替手段と互換性テストを用意します。"
permalink: /ja/c-sharp/attribute-obsolete/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-05
last_modified_at: 2027-01-01
---

## 概要
ObsoleteAttributeは今後使わない型やメンバを指定します。ソースコードから参照するとコンパイラが説明付き警告またはエラーを出します。保守方針を示し、代替APIへ誘導して古いコードを段階的に削除できます。ただし属性だけでメソッドを削除したりバイナリ互換性を保証したりするわけではありません。

## 1. 警告とエラー
```csharp
using System;

public class Geometry
{
    [Obsolete("Use CalculateArea(double radius) instead.", false)]
    public double CalculateCircleArea(int radius)
        => CalculateArea(radius);

    public double CalculateArea(double radius)
    {
        if (radius < 0) throw new ArgumentOutOfRangeException(nameof(radius));
        return Math.PI * radius * radius;
    }

    [Obsolete("This legacy method was discontinued. Use CalculateArea.", true)]
    public double UnsafeLegacyArea(int radius)
        => CalculateArea(radius);
}

// In Main:
// var geometry = new Geometry();
// Console.WriteLine(geometry.CalculateCircleArea(5)); // Warning
// Console.WriteLine(geometry.CalculateArea(5)); // Normal
```
第2引数falseは警告、trueは通常のソース利用をコンパイルエラーにします。警告段階では旧メソッドを残し、新しい実装へ委譲できます。半径5ではどちらも約78.54です。エラー化は移行機会を提供した後に検討します。

## 2. 廃止のライフサイクル
引数・動作を明確にした代替機能を先に提供します。旧メソッドに具体的な移行メッセージを付け、変更対象バージョンを記録します。互換期間を設け、必要に応じ明確な破壊的変更リリースで削除します。Obsoleteが増え過ぎるとAPIが読みにくくなるので削除予定を管理します。

## 3. 利用者の体験を検証
各メソッドを使う例をコンパイルして診断を確認し、移行期間の旧利用者と代替機能の動作をテストします。実行時・リフレクションによる利用は別に調査します。trueにしても旧バイナリの実行を禁止するわけではなく、実際の削除は別の互換性変更として扱います。
