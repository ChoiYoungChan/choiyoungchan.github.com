---
layout: single
lang: ja
locale: ja-JP
title: "UnityのAndroidアプリ名を言語別リソースでローカライズする"
excerpt: "アプリ表示名、言語別リソース、Androidの修飾子を設定し、多言語で動作確認します。"
description: "アプリ表示名、言語別リソース、Androidの修飾子を設定し、多言語で動作確認します。"
permalink: /ja/unity/auto-localize/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-19
last_modified_at: 2027-01-01
---

## アプリ名のローカライズ

モバイルアプリを海外配信する場合、ランチャー上のアプリ名やUIを各言語に合わせる必要があります。本例はAndroid端末に表示されるアプリ名の変更であり、ゲーム内文字列やストア掲載情報を自動翻訳するものではありません。元記事はAndroidを対象としています。iOSではXcodeプロジェクトの表示名リソースをローカライズするか、同等のビルド設定を別途自動化します。

## 1. 言語別リソースファイルを作成する

同じリソースキーを使い、言語ごとに表示したい値を記述したstrings.xmlを作成します。

```xml
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">My Game</string>
</resources>
```

例えば日本語用ではマイゲーム、韓国語用では내 게임をMy Gameの代わりに設定します。対象ロケールに一致しない端末用の既定values/strings.xmlも用意します。

```text
res/
  values/strings.xml
  values-en/strings.xml
  values-ko/strings.xml
  values-ja/strings.xml
  values-zh-rCN/strings.xml
  values-zh-rTW/strings.xml
```

![言語ごとのリソースディレクトリ](https://user-images.githubusercontent.com/40765022/208286790-aa434025-0ac3-4d4a-9ee9-d49edf9f38e0.png)

各言語ディレクトリ内へ対応するstrings.xmlを配置します。

![言語別XMLリソースファイル](https://user-images.githubusercontent.com/40765022/208286764-2657dafd-6a92-4e93-b8ff-ee0d57d03c0b.png)

## 2. Androidビルドにリソースを追加する

元記事の旧Unity方式ではAssets/Plugins/Android/resの下に各言語ディレクトリを配置します。生のリソースディレクトリは全Unity版で対応しているわけではありません。新しいGradleベースのプロジェクトでは、対応するAndroidライブラリモジュールやAARとしてリソースをパッケージ化するか、既存のGradleカスタマイズ方法を利用します。

![旧方式のAndroidプラグイン格納先](https://user-images.githubusercontent.com/40765022/208286762-e693892c-f51b-43be-995f-2c0e7c3a9c44.png)

![Unityプロジェクト内のリソース構成](https://user-images.githubusercontent.com/40765022/208286763-3a7ad5bb-8b11-4cc2-a00b-abc0c61f2591.png)

マージ済みAndroidManifestのラベルが@string/app_nameなど目的のリソースを参照していることを確認します。プロジェクトにより生成キーが異なる場合があるため、実際のラベル参照を使用し、同一リソース構成内でキーが重複しないようにします。

## 3. 多言語で確認する

テスト端末へインストールし、システム言語または対応しているアプリ言語を英語・韓国語・日本語・中国語へ変更してランチャーの表示名を確認します。既定言語も試しましょう。切り替わらない場合はマージ済みリソースとManifestを調べます。ゲーム内UIについては翻訳可能なString Table、フォント、レイアウト確認を含むローカライズ機能を用意します。
