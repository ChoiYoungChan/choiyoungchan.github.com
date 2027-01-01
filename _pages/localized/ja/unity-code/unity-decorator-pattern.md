---
layout: single
lang: ja
locale: ja-JP
title: "UnityのDecorator Pattern：ログ・計測・機能を組み合わせる"
excerpt: "共通インターフェース経由で機能を包み、継承の組み合わせ爆発を避けるC# Decoratorを実装します。"
description: "共通インターフェース経由で機能を包み、継承の組み合わせ爆発を避けるC# Decoratorを実装します。"
permalink: /ja/unity-code/unity-decorator-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-15
last_modified_at: 2027-01-01
---

## Decorator Patternとは

Decoratorは同じインターフェースを実装するオブジェクトを包み、元の処理を呼ぶ前後で機能を追加するパターンです。機能の組み合わせごとにサブクラスを増やす代わりに、実行時にラッパーを組み合わせられます。

[Decorator Patternの概念記事](https://choiyoungchan.github.io/design%20pattern/decorator/)

ゲーム効果の修飾、サービス操作のログや処理時間計測、データ処理での圧縮などに利用できます。UnityEventはコールバック機構でありDecoratorそのものの代替ではありません。操作を包む必要がある場合、Decoratorなら呼び出し順や結果処理を明示できます。

## 実装

IComponentインターフェースと基本処理を実装したUnityコンポーネントを定義します。Decoratorは通常のC#クラスにします。MonoBehaviourはUnityが生成する必要があるため、別コンポーネントを引数に取る独自コンストラクタで生成しないようにします。

```csharp
using System.Diagnostics;
using UnityEngine;

public interface IComponent { void DoSomething(); }

public sealed class BaseComponent : MonoBehaviour, IComponent
{
    public void DoSomething() => UnityEngine.Debug.Log("Base operation");
}

public class Decorator : IComponent
{
    protected readonly IComponent inner;
    public Decorator(IComponent component)
    {
        inner = component ?? throw new System.ArgumentNullException(nameof(component));
    }
    public virtual void DoSomething()
    {
        inner.DoSomething();
        UnityEngine.Debug.Log("Additional functionality");
    }
}

public sealed class LoggingDecorator : Decorator
{
    public LoggingDecorator(IComponent component) : base(component) { }
    public override void DoSomething()
    {
        UnityEngine.Debug.Log("Logging before");
        try { base.DoSomething(); }
        finally { UnityEngine.Debug.Log("Logging after"); }
    }
}

public sealed class TimingDecorator : Decorator
{
    public TimingDecorator(IComponent component) : base(component) { }
    public override void DoSomething()
    {
        Stopwatch timer = Stopwatch.StartNew();
        try { base.DoSomething(); }
        finally
        {
            timer.Stop();
            UnityEngine.Debug.Log($"Elapsed: {timer.Elapsed.TotalMilliseconds:F3} ms");
        }
    }
}
```

BaseComponent参照を設定したうえで、呼び出し側からラッパーを組み合わせます。

```csharp
IComponent operation = new TimingDecorator(new LoggingDecorator(baseComponent));
operation.DoSomething();
```

外側のTimingDecoratorは内側のLoggingDecoratorと基本処理の両方を計測します。finallyを用いると内側が例外を投げても終了時ログと計測処理を実行できます。高頻度の処理ではログ自体の負荷も考慮します。

## 長所と短所

既存クラスを変更せず機能追加でき、同一インターフェースの複数コンポーネントでDecoratorを再利用できます。一方で多重ラッパーは調査を複雑にし、順番によって結果が変化し、呼び出しコストも増える場合があります。明確な少数のラッパーを用意し、処理順と例外伝播をテストしましょう。

描画やInspectorプロパティが必要な機能はUnityコンポーネント側に置き、Awakeや構成処理で通常C#のDecoratorを組み立てると役割を分離できます。
