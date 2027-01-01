---
layout: single
lang: ja
locale: ja-JP
title: "UnityのSingleton Pattern：通常・MonoBehaviour・ジェネリックの4種類"
excerpt: "4種類のSingleton実装を比較し、GameObjectの重複や不適切な生成、ライフサイクル問題を防ぎます。"
description: "4種類のSingleton実装を比較し、GameObjectの重複や不適切な生成、ライフサイクル問題を防ぎます。"
permalink: /ja/unity-code/singleton-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-15
last_modified_at: 2027-01-01
---

## UnityでのSingleton

Singletonは一定のスコープで一つの共有インスタンスを利用するパターンです。Unityでは設定、音声、ゲーム状態などのサービスで使用されます。ここでは初期化・ライフサイクルの異なる4種類を比較します。

[Singletonの設計パターン記事](https://choiyoungchan.github.io/design%20pattern/singleton/)

### 1. 通常のC# Singleton

```csharp
public sealed class SettingsService
{
    public static SettingsService Instance { get; } = new SettingsService();
    private SettingsService() { }
    public void ResetSettings() { /* reset state */ }
}
```

privateコンストラクタで外部から別インスタンスを作るのを防ぎます。静的初期化でロードされた型につき一つのインスタンスを作ります。GameObject、エンジンイベント、Inspectorを必要としないロジックに適しています。

### 2. MonoBehaviourのSingleton

MonoBehaviourをnewで生成してはいけません。シーン内GameObjectに追加するか対応PrefabをInstantiateします。次の例は重複するManagerを破棄し、最初のルートGameObjectをシーン間で維持し、破棄時に参照を解除します。

```csharp
using UnityEngine;
public sealed class GameManager : MonoBehaviour
{
    public static GameManager Instance { get; private set; }
    void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }
    void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }
}
```

ルートGameObjectに一つのGameManagerを配置します。シーン内だけで使う場合はDontDestroyOnLoadを省きます。他コンポーネントがInstanceを使用する時点で初期化済みであることを確かめます。

### 3. MonoBehaviourのジェネリックSingleton

```csharp
using UnityEngine;
public abstract class ComponentSingleton<T> : MonoBehaviour
    where T : ComponentSingleton<T>
{
    public static T Instance { get; private set; }
    protected virtual void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = (T)this;
    }
    protected virtual void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }
}
public sealed class AudioManager : ComponentSingleton<AudioManager> { }
```

基底クラスで重複処理を共通化し、具象コンポーネントごとに静的Instanceを持ちます。具象型をGameObjectに追加し、AudioManager.Instanceで使用します。AwakeやOnDestroyをオーバーライドするときは基底メソッドを呼びます。任意のプロパティアクセス中に自動的にGameObjectを生成するより、シーンで明示的に用意した方が初期状態や重複コンポーネントを制御しやすくなります。

### 4. MonoBehaviourを使わないジェネリックホルダー

```csharp
public static class Singleton<T> where T : class, new()
{
    public static T Instance { get; } = new T();
}
```

new()制約で公開引数なしコンストラクタを要求し、Activatorによる実行時失敗を避けます。閉じたジェネリック型ごとに一つの管理インスタンスを保持しますが、その公開コンストラクタを直接呼び出すことは防げません。厳密な一意性が必要なら1番の方法や制御されたFactoryを使います。

## 注意点とテスト

Singletonに責務が集中すると結合度が高くなり、開放閉鎖原則やテスト容易性を損ないます。シーン変更時の破棄順、Domain Reload設定、マルチスレッドも考慮します。Unityオブジェクトの操作は基本的にメインスレッドで行います。

重複Manager、シーン移行、終了、Playモードの繰り返しを試します。一つの機能でしか使わないサービスなら、グローバルSingletonより明示的な参照・依存関係注入の方がテストしやすい場合があります。
