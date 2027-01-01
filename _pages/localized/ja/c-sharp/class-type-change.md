---
layout: single
lang: ja
locale: ja-JP
title: "C# isとas：安全な参照型変換とインターフェイスのパターンマッチ"
excerpt: "型検査、nullableな変換、キャスト、インターフェイス呼び出しを比較します。"
description: "型検査、nullableな変換、キャスト、インターフェイス呼び出しを比較します。"
permalink: /ja/c-sharp/class-type-change/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-27
last_modified_at: 2027-01-01
---

## 概要
C#のisは実行時の型互換性を検査します。asは対応する変換を試し、不適合ならInvalidCastExceptionではなくnullを返します。参照型の例では新しいDogやCatが生成されるのではなく、同じオブジェクトを異なる型の参照として扱います。

## 1. 型検査と変換
```csharp
using System;

Animal myAnimal = new Dog();
Console.WriteLine(myAnimal is Dog); // True
Dog? myDog = myAnimal as Dog;
Cat? myCat = myAnimal as Cat;
Console.WriteLine(myDog is not null); // True
Console.WriteLine(myCat is null); // True

static void MakeSound(object? obj)
{
    if (obj is IAnimal animal)
        animal.Speak();
    else
        Console.WriteLine("Not an animal");
}
MakeSound(myDog); // Woof!
MakeSound("Not an animal");
MakeSound(null);

interface IAnimal { void Speak(); }
class Animal { }
class Dog : Animal, IAnimal
{
    public void Speak() => Console.WriteLine("Woof!");
}
class Cat : Animal { }
```
is Dogはbool、obj is IAnimal animalは型検査と変数束縛を同時に行う宣言パターンです。asは参照型とnullable値型に使用でき、通常の非null許容構造体には使えません。明示的なキャストは互換性がない場合に例外を発生させ得ます。

## 2. 比較
| 演算子 | 不適合時 | 用途 |
|---|---|---|
| is | false | 条件判定、宣言パターン |
| as | null | 任意変換後にnull確認 |
| (T)キャスト | 例外の可能性 | 確実な契約、または失敗を明示 |

![isとasの元の比較図](https://github.com/user-attachments/assets/7d7d75ce-9677-41d4-82c1-a0b8d7b74af7)
元の比較画像は型変換の選択肢を示しています。一般的な多態性では繰り返しダウンキャストするより共通インターフェイスに依存します。例ではIAnimalを実装したDogを扱い、文字列やnullを安全に区別します。

## 3. テスト
適合派生型、不適合派生型、null、必要ならボックス化された値を確認します。asで返るnullable変数はメンバ参照前に確認します。is/asをユーザー定義の数値変換演算子と混同しないでください。対応する実行時型互換性の規則に従います。
