---
layout: single
lang: ja
locale: ja-JP
title: "UnityのObserver Pattern：C#イベントとライフサイクルに合う購読"
excerpt: "DelegateとEventでSubjectとUIなどのObserverを分離し、購読を適切に解除します。"
description: "DelegateとEventでSubjectとUIなどのObserverを分離し、購読を適切に解除します。"
permalink: /ja/unity-code/unity-observer-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-27
last_modified_at: 2027-01-01
---

## Observer Patternとは

Subject（主題）の状態が変更されるとObserver（観察者）へ通知するパターンです。Subjectは具象Observerの型を知らなくてもよいため、UI更新、イベント処理、GameObjectの相互作用を独立して拡張できます。

[Observer Patternの概念記事](https://choiyoungchan.github.io/design%20pattern/observer/)

C#のeventで実装できます。UnityEventはInspectorからリスナーを構成でき、デザイナーが設定する操作に適しています。どちらもObserver的な挙動を構成できるので、ライフサイクル、コード、オーサリングの要件で選びます。

## 1. DelegateとEventを持つSubject

Delegateはメソッドのシグネチャを定義し、eventは外部コードを購読・解除に限定します。通知の呼び出しはSubject自身が行います。

```csharp
using System;
using UnityEngine;
public class Subject : MonoBehaviour
{
    public delegate void StateChanged();
    public event StateChanged OnStateChangedEvent;

    public void ChangeState()
    {
        // Update internal state before notifying listeners.
        OnStateChangedEvent?.Invoke();
    }
}
```

## 2. Observerの登録

シーン内の任意のSubjectを検索するより、シリアライズした参照で依存関係を明示します。

```csharp
using UnityEngine;
public class Observer : MonoBehaviour
{
    [SerializeField] Subject subject;
    void OnEnable()
    {
        if (subject != null)
            subject.OnStateChangedEvent += HandleStateChanged;
    }
    void OnDisable()
    {
        if (subject != null)
            subject.OnStateChangedEvent -= HandleStateChanged;
    }
    void HandleStateChanged() => Debug.Log("State changed");
}
```

OnEnableで登録しOnDisableで解除すると、無効化中のコールバックを防げます。実行中にSubjectが変更されるなら、実際に購読した配信元を保持して参照変更前に解除します。

## 長所・注意点・検証

疎結合、監視者の容易な追加・削除、再利用できるイベントロジックが長所です。ただし長寿命Publisherが購読済みインスタンスメソッドを参照し続けるとGCを妨げることがあります。通知時間はリスナー数に応じて増えます。Observerが通知中にSubjectを再変更すると再帰通知が発生する場合があるため、安定した状態遷移や再入防止を設計します。

SubjectとObserverを対象GameObjectへ追加し、Inspectorで参照を設定してボタンやテストスクリプトからChangeStateを呼びます。有効時は一度、無効時はゼロ、再有効化後も重複しないことを確認します。必要なら新しい状態を型付き引数で渡し、値が変化しない場合は通知しないようにします。
