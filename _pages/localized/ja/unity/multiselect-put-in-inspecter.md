---
layout: single
lang: ja
locale: ja-JP
title: "Unity Inspectorの配列へ複数のSpriteやGameObjectをまとめて登録する"
excerpt: "Inspectorを固定し、選択した複数のアセットをシリアライズ済み配列やListへ一括登録します。"
description: "Inspectorを固定し、選択した複数のアセットをシリアライズ済み配列やListへ一括登録します。"
permalink: /ja/unity/multiselect-put-in-inspecter/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-01-19
last_modified_at: 2027-01-01
---

## 配列要素を一つずつ入れる手間を省く

Unityは型の合うアセットやコンポーネント参照をシリアライズできます。例えばprivateのSprite配列にSerializeFieldを付けると、Inspectorから複数のSpriteを割り当てられます。

```csharp
[SerializeField] private Sprite[] sprites;
```

![InspectorのSprite配列](https://user-images.githubusercontent.com/40765022/211181182-4bd616c8-1f2a-4a26-8395-9d7a0969032d.png)

## Inspectorを固定する

Inspector右上の鍵アイコンを有効にすると、ProjectやHierarchyで他のオブジェクトを選択しても現在の表示を保持できます。

![Inspectorの鍵アイコン](https://user-images.githubusercontent.com/40765022/211181181-f930e08c-fbbc-4eb4-9e06-ced5a44785fb.png)

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/multi_select_00.mp4" type="video/mp4"></video>

配列を持つGameObjectやPrefabを選択してInspectorを固定します。ProjectやHierarchyで型の合う複数オブジェクトを選び（範囲はShift、個別はCtrl/Cmd）、配列フィールドへまとめてドラッグします。

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/multi_select_01.mp4" type="video/mp4"></video>

## 結果を確認する

配列を展開して要素数、順番、実際の型、nullの有無を確認します。GameObjectではなく特定コンポーネントを格納したい場合は、配列の型を一致させます。作業後にInspectorのロックを解除し、Prefabアセットへ保存すべき変更のみOverrideを適用します。

シリアライズ可能なList、アイコン一覧、シーン内参照でも有効です。アニメーションフレームなど順序が重要なデータは、複数選択時の並びが意図した順になるとは限らないため必ず確認しましょう。
