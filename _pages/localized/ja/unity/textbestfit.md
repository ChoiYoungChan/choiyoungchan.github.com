---
layout: single
lang: ja
locale: ja-JP
title: "Unityの文字サイズを自動調整する：Best FitとTMP Auto Size"
excerpt: "RectTransformに収まる文字サイズ、最小サイズ、折り返し、多言語レイアウトを確認します。"
description: "RectTransformに収まる文字サイズ、最小サイズ、折り返し、多言語レイアウトを確認します。"
permalink: /ja/unity/textbestfit/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-11-20
last_modified_at: 2027-01-01
---

## 自動サイズ調整が必要な理由

モバイル端末の画面寸法や翻訳後の文字列長はさまざまです。自動調整を使うとRectTransformに合わせて文字サイズを変更できます。旧Unity UI TextではBest Fitという機能で、指定した最小・最大範囲内から利用可能領域に収まるサイズを求めます。

## Best Fitを設定する

Textコンポーネントを選択し、Best Fitを有効にして適切なMin Size、Max Sizeを設定します。

![Text InspectorのBest Fit設定](https://github.com/user-attachments/assets/5fa5a895-16ea-4412-8e46-cd24ece41e43)

例えば次のように設定できます。

```csharp
using UnityEngine.UI;
Text label = GetComponent<Text>();
label.resizeTextForBestFit = true;
label.resizeTextMinSize = 14;
label.resizeTextMaxSize = 32;
```

矩形サイズを変えたり、短いラベルと長いラベルを設定したりして挙動を比較します。

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/bestfit_01.mp4" type="video/mp4"></video>

## TextMeshProの場合

TextMeshProではAuto Sizeと最小・最大フォントサイズを使います。TMP_TextのenableAutoSizing、fontSizeMin、fontSizeMaxも指定できます。折り返し、Overflow、フォント設定を確認してください。表示領域が極端に小さければ、複数行などの複雑な文字列を必ず収められるわけではありません。

## レイアウトの注意点

読みやすい最小サイズを定め、韓国語・英語・日本語で確認し、フォールバックフォントの対応文字も確認します。長い文章はすべて小さくするより柔軟な配置や折り返しを検討します。頻繁に変化する数値表示の自動サイズ調整はレイアウト負荷を増やす場合があるため、文字長の変化が大きい場面を中心に利用します。
