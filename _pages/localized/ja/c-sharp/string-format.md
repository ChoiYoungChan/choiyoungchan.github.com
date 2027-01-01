---
layout: single
lang: ja
locale: ja-JP
title: "C# string.Format：プレースホルダ、数値書式、Unity UI"
excerpt: "値の書式化、カルチャの選択、進捗テンプレートの再利用を学びます。"
description: "値の書式化、カルチャの選択、進捗テンプレートの再利用を学びます。"
permalink: /ja/c-sharp/string-format/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-07-07
last_modified_at: 2027-01-01
---

## 複合書式
string.Formatは番号付きプレースホルダに引数を入れます。{0}が1番目、{1}が2番目の値です。{0,10:F2}のように配置幅や書式も指定できます。テンプレートを再利用すると多言語UIやログに便利です。

## 1. 基本例
```csharp
using System;
using System.Globalization;

Console.WriteLine(string.Format("Hello, {0}!", "John Doe"));
Console.WriteLine(string.Format("{0} is {1} years old, born in {2}",
    "John Doe", 25, 1993));
Console.WriteLine(string.Format("{0}/{1}", 3, 10));
Console.WriteLine(string.Format(CultureInfo.InvariantCulture,
    "{0:F2} ({1:P0})", 12.345, 0.3)); // 12.35 (30 % or 30%, culture-specific)
Console.WriteLine($"Hello, {"John Doe"}!");
```
最初の2行は元の挨拶と複数引数の例を再現し、3行目は3/10を出力します。固定小数点とパーセントではカルチャにより区切り記号や記号位置が変わります。コード内で直接記述する文字列は補間文字列の方が読みやすい場合もあります。

## 2. Unityのステージ進捗に応用する
![ステージ進捗のテンプレートを示すUnity Inspector](https://github.com/ChoiYoungChan/choiyoungchan.github.com/assets/40765022/140f99e1-4dce-452f-a83b-4381559457ed)
UIテキストには{0}/{1}を指定し、値を表示する前にテンプレートを一度保存します。進捗変更時に書式化した文字列を代入します。
```csharp
// Unity uGUI: place {0}/{1} in the Inspector text.
using UnityEngine;
using UnityEngine.UI;

public sealed class StageProgress : MonoBehaviour
{
    [SerializeField] private Text clearText;
    private string formatText;

    private void Awake() => formatText = clearText.text;
    public void UpdateProgress(int clearStageCount, int allStageCount)
    {
        clearText.text = string.Format(formatText, clearStageCount, allStageCount);
    }
}
```
![書式化後のUnityステージ進捗表示](https://github.com/ChoiYoungChan/choiyoungchan.github.com/assets/40765022/edbb8592-7214-498e-a9d2-6495cc96037a)
画像はInspectorのテンプレートと更新後の結果です。TextMeshProなら旧uGUIのTextではなくTMP_Textを使います。Inspectorで参照を設定し、表示値とテンプレートを分離して言語切り替え時に更新します。

## 3. 境界検証
不正なプレースホルダや引数不足ではFormatExceptionが発生します。波括弧自体を表示するには各括弧を2つ重ねます。進捗0、全完了、翻訳テンプレート、異なるカルチャをテストしてください。人向け表示は利用者のカルチャ、機械向け形式は不変カルチャを使い分けます。
