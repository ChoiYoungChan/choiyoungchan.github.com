---
layout: single
lang: ja
locale: ja-JP
title: "Unity PlayerPrefsで小さな設定や簡易進捗を保存・読み込みする"
excerpt: "int・float・stringの保存と既定値、無関係の設定を消さない個別キー削除を紹介します。"
description: "int・float・stringの保存と既定値、無関係の設定を消さない個別キー削除を紹介します。"
permalink: /ja/unity-code/playerpref/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-23
last_modified_at: 2027-01-01
---

## PlayerPrefsの用途

PlayerPrefsはアプリ終了後も簡単なローカル設定を保持する機能です。音量、選択項目、簡易的な進捗などに適し、int、float、stringを保存できます。暗号化保管ではないため、正式な購入権利、金銭的価値、秘密情報、複雑なセーブデータの信頼できる保管先にはしません。

## 値の設定と保存

フィールドごとに意味のある別々のキーを用意します。複数の型で同じキーを使うと結果がわかりにくくなります。

```csharp
PlayerPrefs.SetInt("progress.stage", 4);
PlayerPrefs.SetFloat("audio.volume", 0.75f);
PlayerPrefs.SetString("profile.name", "Player");
PlayerPrefs.Save();
```

Saveは変更を永続ストレージに書き込みます。端末によってゲームプレイが一時的に止まる可能性があるため、毎フレームではなく適切な保存タイミングで呼びます。

## 読み込みと既定値

```csharp
int stage = PlayerPrefs.GetInt("progress.stage", 1);
float volume = PlayerPrefs.GetFloat("audio.volume", 1f);
string name = PlayerPrefs.GetString("profile.name", "Player");
if (PlayerPrefs.HasKey("progress.stage"))
    Debug.Log($"Stage: {stage}");
```

新規インストールでも意味のある初期値を指定します。HasKeyを使うと未設定と初期値を保存済みの場合を区別できます。キーを定数などに集約し、名前変更時のバージョン管理・移行方法も用意します。

## 保存データを削除する

```csharp
PlayerPrefs.DeleteKey("progress.stage");
PlayerPrefs.Save();
// For an explicit complete reset only:
// PlayerPrefs.DeleteAll();
// PlayerPrefs.Save();
```

DeleteKeyは指定キーのみを削除します。DeleteAllはアプリの設定をすべて削除するため、明示的な全初期化時だけに使います。旧UnityのEdit > Clear All PlayerPrefsも利用でき、下図はUnity 2021.3.8f1の画面です。版によってメニュー位置が異なります。

![PlayerPrefsを全消去するEditorメニュー](https://user-images.githubusercontent.com/40765022/209464806-acec0f19-3f76-4d93-8d63-dfd052b5d26d.png)

## テスト

異なる三種類の値を保存してアプリを閉じ、再起動後の読み込みを確認します。progress.stageのみ削除して音量と名前が残ることも確認します。複雑なデータには構造化セーブファイル、権利や残高には信頼できるサーバー側の検証を使います。
