---
layout: single
lang: ja
locale: ja-JP
title: "Unity ScriptableObject入門：再利用可能なデータとPrefabの使い分け"
excerpt: "ScriptableObjectアセットを作成して参照し、共有データと生成するGameObjectの違いを理解します。"
description: "ScriptableObjectアセットを作成して参照し、共有データと生成するGameObjectの違いを理解します。"
permalink: /ja/unity/scriptable_object/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-10-15
last_modified_at: 2027-01-01
---

## ScriptableObjectの基本

ScriptableObjectはGameObjectに直接紐づかず、再利用可能なデータを表現するUnityオブジェクトです。通常はプロジェクト内のアセットとして管理し、Inspectorで編集します。ゲーム設定、アイテム定義、キャラクター基本能力値、レベル記述などに適しています。

[Unity ScriptableObjectマニュアル](https://docs.unity3d.com/ja/2022.3/Manual/class-ScriptableObject.html) · [韓国語版](https://docs.unity3d.com/kr/2022.3/Manual/class-ScriptableObject.html)

### 長所と注意点

一つのアセットを複数コンポーネントで共有できるため、シリアライズデータの重複を減らし中央管理できます。独自フィールドやCustom Inspectorで構造を拡張可能です。アセットと.metaをバージョン管理できます。

共有データは所有関係が重要です。実行中に変更すると参照する全オブジェクトへ影響することがあります。大量のロード済みアセットはメモリを消費し、複雑な関係では設計が必要です。またビルド済みアプリでプレイヤーのセーブデータを永続化する一般的な仕組みではありません。

## ScriptableObjectとPrefabの違い

![ScriptableObjectとPrefabの概念比較](https://github.com/user-attachments/assets/b40c4856-6a7c-45ed-b9c9-33f3183ea0ad)

PrefabはGameObjectの階層とコンポーネントを保存し、キャラクター、敵、環境などを再利用可能なインスタンスとして生成します。ScriptableObjectはインスタンス階層とは独立したデータを保持します。

例えばItemアセットとキャラクター基本能力値アセットを作り、プレイヤーや敵のPrefabから参照します。実行時の各キャラクターのHPやインベントリは各インスタンスに保持し、共有定義を直接書き換えない設計にします。

## アセットを作成する

ScriptableObjectを継承するC#スクリプトを作成し、CreateAssetMenu属性を付けるとAssets > Createからデータを作成できます。

```csharp
using UnityEngine;

[CreateAssetMenu(fileName = "New Item", menuName = "ScriptableObjects/Item")]
public class Item : ScriptableObject
{
    public string itemName;
    public Sprite itemIcon;
    public int itemValue;
}
```

![ScriptableObjectのソース例](https://github.com/user-attachments/assets/1a4496ea-47d5-4a86-914e-7e44dac8d17c)

Projectウィンドウで右クリックし、Create > ScriptableObjects > Itemを選択します。

![Projectウィンドウでアセットを作成する](https://github.com/user-attachments/assets/7a243338-3bf2-41df-91ef-ee498c7e88ec)

![作成されたScriptableObject](https://github.com/user-attachments/assets/24e94f20-f1ed-4ba3-9a3d-0b0d0e5dae04)

Inspectorでデータを入力します。privateのシリアライズ可能なフィールドにはSerializeFieldを使います。複雑なオーサリングではCustomEditorで入力検証やUI改善もできます。

## コンポーネントから参照する

```csharp
using UnityEngine;

public class Player : MonoBehaviour
{
    public Item equippedItem;

    void Start()
    {
        if (equippedItem != null)
            Debug.Log("Equipped item name: " + equippedItem.itemName);
    }
}
```

PlayerをGameObjectに追加し、Inspectorで作成したItemを設定します。二つのPlayerから同じItemを参照してデータが共有されることを確認しましょう。インスタンスごとに異なる実行状態が必要なら、必要な値をコピーするか独立したオブジェクトを作ります。
