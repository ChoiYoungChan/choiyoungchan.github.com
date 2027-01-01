---
layout: single
lang: ja
locale: ja-JP
title: "UnityのDontDestroyOnLoad：シーンを越えるオブジェクトを重複なく維持する"
excerpt: "ルートGameObjectをシーン移行後も維持し、重複生成を防いで寿命を管理します。"
description: "ルートGameObjectをシーン移行後も維持し、重複生成を防いで寿命を管理します。"
permalink: /ja/unity-code/dont-destroy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-14
last_modified_at: 2027-01-01
---

## シーン移行でオブジェクトが消える理由

Unityは通常、別シーンに置き換える際に旧シーンをアンロードし、属するオブジェクトを破棄します。音声Managerやユーザーセッションなど、シーン移行後も維持したいサービスがあります。DontDestroyOnLoadは対象ルートと子階層を新しいシーンロード後も保持します。

```csharp
using UnityEngine;

public class PersistentObject : MonoBehaviour
{
    private void Awake()
    {
        DontDestroyOnLoad(gameObject);
    }
}
```

ルートGameObjectに追加します。メソッド名はDontDestroyOnLoadであり、DontDestroyOnLandではありません。完全に破棄不可能にするものではなく、明示的にDestroyできます。

## 重複を防ぐ3種類の方法

### 1. 重複インスタンスを拒否

Managerが配置されたシーンへ戻ると、対策しなければ新しいインスタンスが生成されます。安定した所有者を決め、新コンポーネントが処理を開始する前に重複を除外します。

```csharp
using UnityEngine;

public sealed class PersistentManager : MonoBehaviour
{
    public static PersistentManager Instance { get; private set; }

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

毎回シーン全体を検索するより、Instance参照で意図した所有者を明示できます。他コンポーネントのAwakeより常に先に初期化されるとは限らないため、必要な初期化順を設計します。

### 2. 起動専用シーンを用意

最初に一度だけ永続サービスを含む小さなシーンを読み込み、その後はゲームシーンを切り替え、サービスを繰り返し生成しない方式です。

![初期化専用シーンの例](https://user-images.githubusercontent.com/40765022/207613269-2d76367e-c33b-4dff-8ed5-e11fd5baa187.png)

基盤とコンテンツを分離できます。開発中にゲームシーンを直接起動した場合も必要な初期化を行うか、不足する依存関係を通知するようにします。

### 3. Prefabまたは永続ルートで複数サービスを管理

複数オブジェクトを独立して永続化する場合、各シーンに散在させるよりライフサイクル所有者やPrefab構成から生成・保持する方が管理しやすい場合があります。

![永続Prefab・ライフサイクル構成の例](https://user-images.githubusercontent.com/40765022/207613273-d022ee4b-75c5-4688-9598-1e142b6d859f.png)

ログアウトやセッション切り替えなど寿命が終了する時点で明示的に解放します。アンロード済みシーンの参照を保持しないようにしましょう。

## テスト

AからBへ移行し、Aに戻ってから再びBへ移行します。意図した永続オブジェクトのみが残り、イベント購読が重複せず、破棄済みシーンへの参照が残らないことを確認します。Playモードのリセットとランタイムで生成されるManagerも試します。
