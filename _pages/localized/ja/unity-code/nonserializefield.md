---
layout: single
lang: ja
locale: ja-JP
title: "UnityのNonSerialized：実行時専用フィールドをシーン保存から除外する"
excerpt: "NonSerializedとSerializeFieldの違いを理解し、キャッシュ・永続化・実行時初期化を分離します。"
description: "NonSerializedとSerializeFieldの違いを理解し、キャッシュ・永続化・実行時初期化を分離します。"
permalink: /ja/unity-code/nonserializefield/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-02-20
last_modified_at: 2027-01-01
---

## NonSerializedとは

Unityは通常、対応するpublicフィールドとSerializeFieldを付けたprivateフィールドをシリアライズします。System名前空間の[NonSerialized]で対象から明示的に除外できます。計算済み状態、一時参照、キャッシュなどシーン・Prefabの編集データに含めたくない値に便利です。

Inspectorに出ないからといって他のC#コードから参照できなくなるわけではなく、アクセス制御や暗号化機能でもありません。SerializeFieldのない通常のprivateフィールドは、シーン保存のためにNonSerializedを指定する必要がない場合が一般的です。

## 使用例

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class PlayerStats
{
    public int health;
    public int mana;
}

public class NonSerializedExample : MonoBehaviour
{
    [SerializeField] private PlayerStats stats;
    [NonSerialized] public int runtimeOnlyData;
    private Dictionary<string, int> cachedValues;
    private int privateData;

    void Awake()
    {
        runtimeOnlyData = 42;
        privateData = 1;
        cachedValues = new Dictionary<string, int>
        {
            { "HealthPotion", 3 },
            { "ManaPotion", 5 }
        };
    }

    public void ShowPotionCount()
    {
        if (cachedValues.TryGetValue("HealthPotion", out int value))
            Debug.Log($"Health Potion Count: {value}");
    }
}
```

statsはInspectorで編集可能なシリアライズ済み設計データです。runtimeOnlyDataは例としてpublicですが、シリアライズから意図的に除外します。Dictionaryは標準Unity Serializationの対象外なので実行時に再構築し、privateDataは通常のprivateフィールドです。毎フレームUpdateでログを出すのではなく、必要な時点に確認します。

## SerializeFieldとの比較

![二つの属性の比較図](https://github.com/user-attachments/assets/85ef6926-582d-4f1d-ac13-819c50971d81)

| 属性 | 用途 |
|---|---|
| SerializeField | 対応するprivateフィールドをUnity Serializationに含め、通常Inspectorに表示 |
| NonSerialized | 本来シリアライズされるフィールドを除外 |
| HideInInspector | 保存対象のまま通常のInspectorから非表示にする |

不要データを保存せずに済みますが、非シリアライズ値はロードや初期化後など適切なタイミングで再構築する必要があります。静的・readonlyフィールド、通常のDictionaryやHashSetなど非対応型はこの属性に関係なく通常Unityでシリアライズされません。

## 動作確認とライフサイクル

Inspectorでstatsを設定し、シーンを保存して再度開き値が保持されることを確認します。PlayモードでShowPotionCountを呼び、実行時データが必要なタイミングで初期化されることを確認します。Enter Play Modeの変更設定やScript Reloadによって実行状態のリセット条件が変わる場合があるので、初期化と所有関係を明示します。アプリ再起動後も保持すべき実行データには別のセーブ方式を用意しましょう。
