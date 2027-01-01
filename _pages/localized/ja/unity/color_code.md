---
layout: single
lang: ja
locale: ja-JP
title: "Unityで16進カラーコードを使って文字色を変更する"
excerpt: "RGB・RGBAの16進数、Rich Text、ColorUtilityを使い、TextとTextMeshProの色を指定します。"
description: "RGB・RGBAの16進数、Rich Text、ColorUtilityを使い、TextとTextMeshProの色を指定します。"
permalink: /ja/unity/color_code/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-11
last_modified_at: 2027-01-01
---

## 色の指定方法

Unityの文字色はInspectorで直接設定する方法と、C#で動的に変更する方法があります。Hexコードは赤・緑・青、必要に応じてAlphaを16進数のバイト値で表します。#FFFFFFは白、#000000は黒、#FF0000は赤、#FF00FFFFは不透明のマゼンタ（RRGGBBAA）です。

InspectorでTextまたはTextMeshProを選び、Color欄を開きます。カラーピッカーにHex入力欄があればコードを指定するとコンポーネント全体の色が変わります。

## 文字列の一部だけ色を変える

3/5のような進捗表示の一部だけ着色する場合はRich Textのcolorタグを使います。旧TextコンポーネントではRich Textを有効にします。

```csharp
using UnityEngine;
using UnityEngine.UI;

public class ProgressText : MonoBehaviour
{
    [SerializeField] Text resultText;
    void Start()
    {
        int clearCount = 3;
        int allStageCount = 5;
        resultText.supportRichText = true;
        resultText.text = $"<color=#FF00FFFF>{clearCount}</color>/{allStageCount}";
    }
}
```

![進捗の数値部分だけ色を指定した表示例](https://user-images.githubusercontent.com/40765022/206886614-7da8f384-6c93-4f8d-863b-8cc9a84ca669.png)

開始タグでクリア数の色を指定し、終了タグで元の色に戻します。ゲームではテスト値を実際のステージ数に置き換えます。任意のユーザー入力をRich Textとして扱う場合はマークアップをエスケープするか無効化します。

## 文字全体を着色する

ColorUtility.TryParseHtmlStringは対応するHTMLカラー文字列をColor型へ変換します。不正な入力ではfalseを返すため、結果を確認して設定誤りを検出します。

```csharp
using UnityEngine;
using UnityEngine.UI;

public class EntireTextColor : MonoBehaviour
{
    [SerializeField] Text resultText;
    void Start()
    {
        resultText.text = "3/5";
        if (ColorUtility.TryParseHtmlString("#008000FF", out Color color))
            resultText.color = color;
        else
            Debug.LogWarning("Invalid color code");
    }
}
```

![解析した緑色を文字全体に設定した表示例](https://user-images.githubusercontent.com/40765022/206888087-bcdbc7d6-07bb-48dc-98b5-25187d371a6f.png)

## TextMeshProの場合

UnityEngine.UI.Textの代わりにTMPro名前空間のTMP_Text、Canvas用TextMeshProUGUI、ワールド空間用TextMeshProを使います。タグを使用するならrichTextを有効にします。ColorUtilityで変換したColorもコンポーネントのcolorに指定できます。

InspectorだけでなくGame Viewで透明度と背景のコントラストを確認します。共通テーマカラーを使うと進捗、警告、状態表示の一貫性を保てます。

[Unity Styled Text資料](https://docs.unity3d.com/Packages/com.unity.ugui@1.0/manual/StyledText.html)
