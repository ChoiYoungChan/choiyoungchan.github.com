---
layout: single
lang: ja
locale: ja-JP
title: "C# interface：契約の定義と交換可能な実装"
excerpt: "IMessageで契約、ポリモーフィズム、複数インターフェイス実装を学びます。"
description: "IMessageで契約、ポリモーフィズム、複数インターフェイス実装を学びます。"
permalink: /ja/c-sharp/interface/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-10
last_modified_at: 2027-01-01
---

## インターフェイスとは
インターフェイスはメソッド、プロパティ、イベントなどのメンバ契約を定義し、クラスや構造体が実装します。利用者は具象実装ではなく契約に依存できます。直接インスタンス化はできず、クラス継承と異なり1つのクラスが複数インターフェイスを実装できます。新しいC#では既定実装も一部可能なため、抽象メソッドの宣言だけに限られません。

## 1. 利用する理由
必要な機能のみ公開し、一つのオブジェクトに複数の見方を提供し、依存関係を分離して契約を明確にし、テスト代替実装を使えます。ただしインターフェイスは機密性の境界ではなく、具象型を知る利用者はキャストできます。共通の状態やprotected処理には抽象クラスも有効です。

## 2. IMessageの例
慣例としてIを名前の先頭に付けます。2つの具象クラスは両方のメソッドを実装します。呼び出し側はIMessageを使うので同じコードでどちらも扱えます。
```csharp
using System;

interface IMessage
{
    void DisplayMessage();
    void SetMessage(string text);
}

class MessageBox : IMessage
{
    private string message = "";
    public void DisplayMessage() => Console.WriteLine(message);
    public void SetMessage(string text) => message = text;
}

class TextMessage : IMessage
{
    private string message = "";
    public void DisplayMessage() => Console.WriteLine(message);
    public void SetMessage(string text) => message = text;
}

class Program
{
    static void Main()
    {
        IMessage messageBox = new MessageBox();
        IMessage textMessage = new TextMessage();
        messageBox.SetMessage("I Love Dog");
        textMessage.SetMessage("More than Cat");
        foreach (var item in new[] { messageBox, textMessage })
            item.DisplayMessage();
    }
}
```
出力はI Love Dog、次にMore than Catです。

## 3. 多態性と検証
ログ出力やテスト用保存を行うIMessage実装を追加し、同じ呼び出しコードが動くか確認します。関係のない処理を一つのインターフェイスに詰め込まず、小さな契約として設計します。複数インターフェイスに衝突するメンバがあれば明示的実装で区別できます。C++でも[純粋仮想関数](https://choiyoungchan.github.io/cpp/interface/)で似た設計ができます。
