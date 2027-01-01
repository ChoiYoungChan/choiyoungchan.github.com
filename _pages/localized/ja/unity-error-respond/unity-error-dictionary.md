---
layout: single
lang: ja
locale: ja-JP
title: "Unityのよくある小さなエラーと対処法まとめ"
excerpt: "文字コード、テクスチャ、プロジェクトパス、Legacyアニメーション、描画、UIの実践的なトラブル対応集です。"
description: "文字コード、テクスチャ、プロジェクトパス、Legacyアニメーション、描画、UIの実践的なトラブル対応集です。"
permalink: /ja/unity-error-respond/unity-error-dictionary/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-25
last_modified_at: 2027-01-01
---

## 1. 原因不明の構文エラー

古いMonoDevelopなどでコピーしたコードに未対応文字が含まれると、見た目は正しくてもコンパイルが止まる場合があります。テキストエディターでスクリプトを開き、UTF-8で保存します。ツールが要求する場合のみBOM付きUTF-8を選びます。スマートクォート、不可視文字、直前の行の構文も確認しましょう。韓国語コメントの末尾にピリオドを追加する方法は旧エディター用の回避策であり、C#の一般的な要件ではありません。

## 2. Texture Read/Writeの問題

Texture2Dのピクセルを読み書きする際のエラーは、CPUから読めるデータを保持せずにインポートした場合に発生します。テクスチャのインポート設定でRead/Writeを有効にしてApplyします。旧UnityではAdvancedのTexture Type内に設定がありました。有効にするとメモリ消費が増える場合があるため、CPU処理が必要なテクスチャに限定します。Standaloneで動いてモバイルで失敗する場合は、対象プラットフォームのテクスチャ形式対応も確認します。

## 3. 別のUnityプロジェクトを開けない

古いSDKやツールが非ASCII文字や長いパスを適切に処理できないことがあります。メタ情報とプロジェクト設定を保持して短いローカルディレクトリへコピーし、再度開きます。韓国語などの文字自体が必ず非対応とは判断せず、ログで確認します。

## 4. Unityをダウングレードしてから致命的なエラー

新版Unityで保存したプロジェクトやサンプルアセットには旧版との互換性がない場合があります。唯一のプロジェクトを旧版で開くのではなく、更新前のクローンやバックアップを使います。WindowsのPublic Documents下のUnity Projectsに異なる版のサンプルが存在する場合、不要と確認できたサンプルだけを分離・整理します。

## 5. Androidポーティングの「invocation failed」

歴史的にUnity 4.1.3fとAndroid SDK Revision 22の組み合わせでAndroidビルドが失敗する例がありました。当時の回避策はUnity 4.1.4以降への更新、または対応する旧SDKの使用でした。これらは新規アプリの推奨バージョンではありません。最近のプロジェクトではGradleログの最初の原因を特定して、SDK、NDK、JDK、AGPをUnity版に揃えます。

## 6. アニメーションが再生されない

"The AnimationClip ... used by the Animation component ... must be marked as Legacy" は、旧Animationコンポーネントに非Legacyのクリップを設定したときに発生します。意図的に旧Animationを使う場合はインポート済みモデル・アニメーションのLegacy設定を確認します。AnimatorとMecanimを使っているプロジェクトなら、無条件にLegacyへ設定せず、対応するクリップとAnimator Controllerを利用します。

## 7. その他よくあるエラー

| 症状 | 最初に確認する項目 |
|---|---|
| オブジェクトが見えない | 有効状態、Renderer、Material、レイヤーとCameraのCulling Mask、位置、クリッピング |
| 文字が切れる | RectTransform、アンカー、TextMeshProのOverflow、折り返し、サイズ |
| ボタンが反応しない | Interactable、EventSystem、Raycastを遮る要素、Input Module、OnClickリスナー |
| エラーの意味が不明 | 最初の例外とスタックトレース、Unity版、対象OS、パッケージ版を控え、ドキュメントやコミュニティで調査 |

バグ報告には最小再現手順、期待値、実際の結果を書きます。複数の回避策を同時に試すのではなく、一つずつ条件を変えて原因を特定しましょう。

## 参考

* [Unityコミュニティ（旧フォーラムURL）](https://forum.unity.com/)
* [Unity Answers（旧サービス）](https://answers.unity.com/)
* [Unityマニュアル](https://docs.unity3d.com/)
