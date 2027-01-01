---
layout: single
lang: ja
locale: ja-JP
title: "UnityのSerializeField：privateフィールドをInspectorで編集する"
excerpt: "対応型、独自データクラス、コレクション、シーン保存データと実行時データの違いを説明します。"
description: "対応型、独自データクラス、コレクション、シーン保存データと実行時データの違いを説明します。"
permalink: /ja/unity-code/serializefield/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-02-15
last_modified_at: 2027-01-01
---

## SerializeFieldとは

SerializeFieldは対応するprivateフィールドをUnityのシリアライズ対象にし、通常Inspectorで表示します。他スクリプトにpublicとして公開せず、プロジェクトの編集データを設定できます。シーン、Prefab、アセットの保存対象になりますが、実行時に変更した値が自動的にゲームのセーブデータになるわけではありません。

## 対応フィールド

対応する型の非static・非const・非readonlyフィールドをシリアライズできます。数値、string、enum、Vector3、GameObject、他のUnityEngine.Object参照などが代表例です。Serializableの通常C#クラス、対応型の配列、List<T>も利用できます。Dictionary、HashSet、入れ子コンテナは通常のUnity Serializationでは基本的に未対応です。Propertyは通常のフィールドではありません。対応する自動プロパティのBacking Fieldに[field: SerializeField]を付ける方法は別の仕組みです。

## 使用例

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class ItemDefinition
{
    public string name;
    public int price;
    public float weight;
}

public class SerializeFieldExample : MonoBehaviour
{
    [SerializeField, Range(0, 100)] private int playerHealth = 100;
    [SerializeField] private float speed = 5f;
    [SerializeField] private string playerName = "Hero";
    [SerializeField] private ItemDefinition equippedItem;
    [SerializeField] private ItemDefinition[] inventory;
    [SerializeField] private List<ItemDefinition> itemList;

    private Dictionary<string, int> itemMap;

    void Awake()
    {
        itemMap = new Dictionary<string, int>
        {
            { "Potion", 10 },
            { "Key", 7 }
        };
        Debug.Log($"Player: {playerName}, Health: {playerHealth}");
        if (equippedItem != null)
            Debug.Log($"Equipped: {equippedItem.name}");
    }
}
```

Inspectorでprivateフィールドを設定し、シーンまたはPrefabを保存します。ItemDefinitionにはSerializableを付けて対応フィールドをシリアライズします。Dictionaryは実行時データとしてAwakeで生成します。Unity Objectの参照と通常のC#クラスは異なるシリアライズ方式なので、複雑な共有参照ではSerializeReferenceや独立アセットの設計が必要なことがあります。

## 長所・注意点

C#のアクセス制御によるカプセル化を保ちながら編集データを保存できます。一方、Inspectorからの変更はSetterを経由しない場合があります。初期化時または必要に応じてOnValidateで範囲・必須参照を検証します。Range属性はInspectorのUIを制御するもので、実行時の任意の代入を全て制限するわけではありません。

デザイナーが本当に必要な項目だけ公開し、実行時の内部データをすべてInspectorに並べないようにします。非対応の循環・入れ子データは避けるか、対応する明示的な表現に変換します。保存・再ロード・Prefab生成を試し、値が意図せず戻る場合はシリアライズ条件、Prefab Override、実行時代入を区別して調査しましょう。
