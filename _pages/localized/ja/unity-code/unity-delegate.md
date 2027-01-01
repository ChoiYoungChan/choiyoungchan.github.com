---
layout: single
lang: ja
locale: ja-JP
title: "UnityのDelegate：名前付きメソッド・Lambda・Action・Func・UnityAction"
excerpt: "C# DelegateとUnityActionを実行例で比較し、イベント購読の扱いを理解します。"
description: "C# DelegateとUnityActionを実行例で比較し、イベント購読の扱いを理解します。"
permalink: /ja/unity-code/unity-delegate/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-12
last_modified_at: 2027-01-01
---

## Delegateの概念

Delegateは引数と戻り値のシグネチャが決まったメソッド（または呼び出しリスト）への型安全な参照です。Unityコードで呼び出す処理を直接固定せず、値として渡せます。

[関連C# Delegate記事](/c%20sharp/delegate/)

Unityでは通常の.NET DelegateとUnityEngine.EventsのUnityActionを利用できます。シグネチャが適合すれば名前付きメソッド、匿名メソッド、Lambdaを割り当てられます。

## 匿名メソッドとLambda

```csharp
delegate void Test();
Test anonymous = delegate () { Debug.Log("Anonymous"); };
Test lambda = () => Debug.Log("Lambda");
```

(x, y) => x + yのようなLambdaは簡潔な記述に適しています。キャプチャした変数はDelegateの環境に含まれるため、ループ変数や参照オブジェクトの寿命に注意します。

## Action・Func・UnityAction

System.Actionは戻り値なしの.NET定義済みDelegateです。Func<T, TResult>は結果を返し、最後のジェネリック引数が戻り値の型です。UnityActionはUnityEventやUnityのイベントAPIで用いられるDelegateです。

```csharp
using System;
using UnityEngine;
using UnityEngine.Events;

public class TestDelegate : MonoBehaviour
{
    delegate void Test();
    delegate int BinaryOperation(int x, int y);

    void Start()
    {
        Test named = ShowLog;
        named();

        Test anonymous = delegate () { Debug.Log("Anonymous"); };
        anonymous();

        Test lambda = () => Debug.Log("Lambda");
        lambda();

        BinaryOperation add = (x, y) => x + y;
        Debug.Log(add(2, 3));

        Action action = ShowLog;
        action();

        Action another = () => Debug.Log("Action lambda");
        another();

        Func<int, string> format = AddNumber;
        Debug.Log(format(10));

        UnityAction unityAction = ShowLog;
        unityAction();
    }

    void ShowLog() => Debug.Log("Delegate Test Log");
    string AddNumber(int number) => $"Output: {number}";
}
```

GameObjectにコンポーネントを追加して実行します。Consoleには各コールバック、2+3の結果の5、10を整形した文字列が表示されます。

## リスナーのライフサイクル

Delegateは対象インスタンスへの参照を保持する場合があります。C# eventの購読やUnityEventのAddListenerは、通知が不要になったときに対応する解除処理を行います。Lambdaを解除するには見た目が同じ新しいLambdaではなく、登録済みのDelegateインスタンスを保持します。

購読者がいないことを許容する場合はcallback?.Invoke()を使います。必須の処理なら初期化時に依存関係を確認し、コールバック漏れが黙って隠されないようにします。
