---
layout: single
lang: ja
locale: ja-JP
title: "C#デリゲート：型付きコールバックと引数・戻り値"
excerpt: "デリゲートの宣言と呼び出し、Action・Func・コールバックの設計を解説します。"
description: "デリゲートの宣言と呼び出し、Action・Func・コールバックの設計を解説します。"
permalink: /ja/c-sharp/delegate/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-12
last_modified_at: 2027-01-01
---

## 概要
デリゲートは互換性のあるメソッドを指す型安全な参照です。関数を値として渡せるため、コールバックや処理完了通知に利用されます。宣言時に引数型と戻り値型を指定し、その契約に従って呼び出します。

## 1. 引数なし・引数あり・戻り値あり
次の1番目は引数なしでvoid、2番目は文字列を受け取り、3番目は文字列を返します。MeetFriendは挨拶を出力してから渡されたメソッドを呼ぶ例です。
```csharp
using System;

delegate void TextCallback();
delegate void MessageCallback(string text);
delegate string Transform(string text);

class Program
{
    static void ShowText() => Console.WriteLine("Test Delegate");
    static void Reply() => Console.WriteLine("Fine, and you?");
    static void MeetFriend(TextCallback callback)
    {
        Console.WriteLine("Hey, how have you been?");
        callback();
    }

    static void Main()
    {
        TextCallback first = ShowText;
        first();

        MessageCallback print = Console.WriteLine;
        print("Test Delegate");

        Transform echo = text => text;
        Console.WriteLine(echo("Test Delegate"));
        MeetFriend(Reply);
    }
}
```
Test Delegateが3回、続いて挨拶と返事が表示されます。互換性のあるメソッドグループを直接代入でき、ラムダ式でもインスタンスを作れます。

## 2. 標準デリゲート型
```csharp
Action<string> print = Console.WriteLine;
Func<int, int, int> add = (a, b) => a + b;
print(add(2, 3).ToString()); // 5
```
Actionはvoidを返すメソッド、Funcの最後の型引数は戻り値です。+=で複数メソッドを結合すると登録順に呼び出されます。イベント通知にはeventを使用し、宣言型以外から勝手に呼び出し・置換されることを防ぎます。

## 3. 実務上の注意
デリゲートを呼んでも自動的に非同期にはなりません。awaitが必要なら`Func<Task>`を使用して待ちます。任意のコールバックは?.Invokeでnullを考慮し、購読終了時にイベントハンドラを解除します。発行側が購読者を保持し続ける場合があるためです。[Unityでのデリゲート](https://choiyoungchan.github.io/unity%20code/unity-delegate/)も参照してください。
