---
layout: single
lang: ja
locale: ja-JP
title: "Unityでマテリアルがピンクになる原因とURP・シェーダーの対処法"
excerpt: "シェーダー欠落や互換性を調べ、URPに適合させて表示を確認します。"
description: "シェーダー欠落や互換性を調べ、URPに適合させて表示を確認します。"
permalink: /ja/unity-error-respond/material-urp-issue/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-02-17
last_modified_at: 2027-01-01
---

## 症状：オブジェクトがピンク色になる

マテリアルや3Dシーン全体が明るいマゼンタ色で表示される場合、Unityのエラーシェーダーが使われている可能性が高いです。モデルの形状ではなく、シェーダーやレンダーパイプライン設定に問題があることが多いです。

![ピンク色になったマテリアルの例](https://github.com/user-attachments/assets/71f6ea93-60b8-4151-bad0-31a0814e03d2)

![エラーシェーダーで表示された別のオブジェクト](https://github.com/user-attachments/assets/27609eff-6927-4b30-8981-3b2ed5eb7331)

## 主な原因

1. **シェーダーの欠落・コンパイル失敗：** ファイルが削除された、インポートが不完全、構文エラーなどが考えられます。Consoleのシェーダーエラーを確認します。
2. **レンダーパイプラインの不一致：** Built-in、URP、HDRPでは対応するシェーダーが異なります。Built-inのStandardマテリアルは自動的にURP Litにはなりません。
3. **バージョン不整合：** シェーダーや関連パッケージのAPIが導入済みのUnityやパイプラインバージョンに対応していない場合があります。
4. **マテリアル設定の不備：** 有効なシェーダーが割り当てられていない、あるいは選択したプロパティや描画モードにシェーダーが対応していない場合があります。
5. **その他の問題：** アセットのインポート失敗、非対応のグラフィックスAPI、ドライバーなどもコンパイル異常の原因になります。

## 有効なレンダーパイプラインを確認する

Project SettingsのGraphicsとQualityを確認します。Qualityレベルに割り当てたパイプラインアセットが全体設定を上書きする場合があります。マテリアルのShader欄が有効なパイプラインに対応しているか調べましょう。

### URP用マテリアルへの変換

古いUnityでは次のようなメニューが利用できます。

```text
Edit > Render Pipeline > Universal Render Pipeline > Upgrade Selected Materials
```

Unityのバージョンによってメニュー名が異なります。Render Pipeline Converterが利用できる場合は、対応しているBuilt-inマテリアルの変換に使用できます。事前にバックアップし、独自シェーダーは手動移行が必要か確認します。

![旧エディターのマテリアル変換メニュー例](https://github.com/user-attachments/assets/adbbcdb5-03cd-4f71-9013-5311807b9de7)

### マテリアルを再インポートする

変換後も古いインポート情報が残る場合、対象マテリアルを右クリックしてReimportを実行します。

![マテリアルを再インポートする画面](https://github.com/user-attachments/assets/1cde58a3-fa46-4ba0-b829-e9f30c79033a)

### シェーダーとプロパティの確認

マテリアルの値を変更するだけで再描画され、問題が解消したように見えることもあります。しかし根本的な修正とは限りません。テクスチャスロット、キーワード、Surface Type、Consoleのエラーを確認します。独自シェーダーは対象パイプライン用に実装する必要があります。

![マテリアル設定の確認](https://github.com/user-attachments/assets/d39a899c-b7ac-4f6e-b816-5509c020a049)

## 動作確認

まず新規URP Litマテリアルを割り当てて表示を比較します。新規マテリアルだけ正常なら、元アセットやシェーダーの問題に絞れます。Sceneビューと対象端末のビルドの両方で確認し、プラットフォーム固有のシェーダーバリアントも正しくコンパイルされることを確かめましょう。
