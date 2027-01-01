---
layout: single
lang: ja
locale: ja-JP
title: "UnityのRich Textで同じ行の文字サイズを部分的に変更する"
excerpt: "sizeタグ・colorタグを使い、テキストオブジェクトを増やさず数値を強調します。"
description: "sizeタグ・colorタグを使い、テキストオブジェクトを増やさず数値を強調します。"
permalink: /ja/unity/text_size/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-11
last_modified_at: 2027-01-01
---

## Rich Textで一部だけサイズ変更する

スコアや進捗表示では、文字列全体ではなく特定の数値だけを強調したい場合があります。Textを二つ並べる方法もありますが、同一行・レイアウトを維持するならRich Textのsizeタグが便利です。

```csharp
using UnityEngine;
using UnityEngine.UI;
public class StageText : MonoBehaviour
{
    [SerializeField] Text resultText;
    void Start()
    {
        int cleared = 3, total = 5;
        resultText.supportRichText = true;
        resultText.text = $"<size=45>{cleared}</size><size=25>/{total}</size>";
    }
}
```

InspectorでTextを割り当ててRich Textを有効にします。この例はクリア数を大きくし、総ステージ数を小さく表示します。

![同じ行で異なる文字サイズを使用した表示](https://user-images.githubusercontent.com/40765022/206887717-5ab382e0-be64-4fcc-88c0-2fc82d12eea6.png)

## 色とサイズを組み合わせる

タグは入れ子にできます。内側のcolorタグを閉じてからsizeタグを閉じます。

```csharp
resultText.text =
    $"<size=45><color=#FF00FFFF>{cleared}</color></size>" +
    $"<size=25>/{total}</size>";
```

![文字色とサイズを組み合わせた表示](https://user-images.githubusercontent.com/40765022/206887719-8373b859-0259-4bcb-b19b-e9cdd8be465a.png)

## 注意点

TextMeshProでは旧UI Textの代わりにTMP_Textを割り当て、richTextを有効にします。大きな文字が含まれると行高が変わり、矩形が小さければ文字が切れる場合があるため、CanvasやOverflowも確認します。長い翻訳文を表示するために全体を読みづらい大きさまで縮小しないよう、各言語の数字・ラベル、各画面比率で検証しましょう。個別の位置合わせ、レイアウト、アニメーションが必要ならTextを分ける方法も適しています。
