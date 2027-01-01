---
layout: single
lang: ja
locale: ja-JP
title: "Unity InspectorのDebug Modeでシリアライズ状態を調査する"
excerpt: "コードのブレークポイントと併用し、InspectorのDebug Modeでシリアライズ状態と参照を調べます。"
description: "コードのブレークポイントと併用し、InspectorのDebug Modeでシリアライズ状態と参照を調べます。"
permalink: /ja/unity/debug-mode/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-06-20
last_modified_at: 2027-01-01
---

## 二つのデバッグ手段

Visual StudioやVS Codeのブレークポイントでは実行を停止して変数、呼び出し履歴、実行状態などを確認できます。Unity InspectorのDebug Modeはこれとは異なり、通常のCustom Inspectorの表示ではなく、選択したUnityオブジェクトの基礎的なシリアライズ済みフィールドを表示します。隠れた設定、予期しない参照、独自エディターに表示されない値を調べる際に役立ちます。

## Inspector Debug Modeを有効にする

1. 対象のGameObjectまたはアセットを選択し、Inspector右上のメニューを開きます。

![Inspectorメニューを開く](https://github.com/user-attachments/assets/d3543601-2c4c-429d-9125-5ce6649e0f99)

2. NormalではなくDebugを選択します。

![Debug Modeの選択](https://github.com/user-attachments/assets/5ff3a062-ea27-4d06-9d12-c6b0e6a669d0)

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/DebugMode.mp4" type="video/mp4"></video>

## 調べる項目

通常のInspectorと表示されたシリアライズ値を比較します。例えばPrefabインスタンスごとに挙動が違う場合、スクリプトの不具合と決めつけず参照とPrefab Overrideを確認します。ただしすべてのprivate実行時変数を表示する機能ではありません。Unityがシリアライズしない通常のC#フィールドはコードデバッグやログで確認します。

Playモード中の設定変更は一時的な場合があります。内部値の変更はCustom Inspectorの入力検証を通らないこともあるため、まず調査に使い、修正は通常のInspectorやソース側で適切に行います。確認後はNormal表示へ戻しましょう。
