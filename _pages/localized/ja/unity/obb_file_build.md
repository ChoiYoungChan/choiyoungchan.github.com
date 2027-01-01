---
layout: single
lang: ja
locale: ja-JP
title: "UnityのAndroid APK＋OBB分割ビルド：用途と設定方法"
excerpt: "旧APK拡張ファイル向けにSplit Application Binaryを使い、Android App Bundleとの違いを理解します。"
description: "旧APK拡張ファイル向けにSplit Application Binaryを使い、Android App Bundleとの違いを理解します。"
permalink: /ja/unity/obb_file_build/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-13
last_modified_at: 2027-01-01
---

## 背景

Androidゲームのリソース容量が配布プラットフォームのアプリダウンロード上限を超える場合があります。従来のGoogle PlayではAPKに拡張データファイル（OBB）を組み合わせ、大容量リソースを別途取得する方法がありました。2022年当時の記事では100MB前後のAPKを例にしていますが、実際の上限と対応形式はストアや配布方式によって異なります。過去の制限が現在のAABにも適用されるとは限りません。

OBBは従来の拡張ファイル方式です。最近のPlayアプリではAndroid App BundleとPlay Asset Deliveryを検討するのが一般的です。要件によってAssetBundleや外部ダウンロードなど他の方式もあります。

[Android拡張ファイルのドキュメント](https://developer.android.com/google/play/expansion-files)

## 従来のUnity分割ビルドの手順

1. Player Settingsを開き、Androidを選択してPublishing Settingsを展開します。

![Player Settingsを開く](https://user-images.githubusercontent.com/40765022/184476664-c7f6b801-c3c8-4e71-a6d9-8a51ccac012d.png)

![AndroidのPublishing Settingsパネル](https://user-images.githubusercontent.com/40765022/184476665-6247457a-f5ac-43fe-aef3-f35eeacedb68.png)

2. 導入済みUnity版とAPK出力モードが対応している場合、Split Application Binaryを有効にします。

![Split Application Binaryの設定](https://user-images.githubusercontent.com/40765022/184476666-a8fa723a-450e-4447-8d11-bc4b9703510a.png)

3. APKと拡張データをビルドします。生成ファイル名はUnity版、Androidパッケージ名、バージョン設定などによって異なります。同じビルドに対応するAPKとOBBを組み合わせます。

## 分割ビルドの確認

意図した従来の配布方法でクリーンな端末にインストールし、APK外のリソースやシーンの読み込み、必要なダウンロード、新版アップデートで古い拡張ファイルとの混在が起きないことを確認します。エクスポート成功のみでは配信が機能するとは限りません。AAB方式ならAsset Deliveryの構成を確認し、想定するバンドル配布方法でテストします。

配布方式や規定は変更されるため、実際のリリース計画の際はプラットフォーム公式資料を確認してください。
