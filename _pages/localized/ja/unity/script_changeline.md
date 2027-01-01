---
layout: single
lang: ja
locale: ja-JP
title: "Unityスクリプトで文字列を改行する：TextArea・改行文字・エスケープ"
excerpt: "Inspectorで入力した複数行文字列と動的テキストを表示し、エスケープの違いを理解します。"
description: "Inspectorで入力した複数行文字列と動的テキストを表示し、エスケープの違いを理解します。"
permalink: /ja/unity/script_changeline/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-12
last_modified_at: 2027-01-01
---

## 改行されない理由

C#の文字列エスケープ `\n` は通常Unityのテキストでも動作します。問題になるのは別の表現です。C#リテラルの `\\n` やInspectorに直接バックスラッシュとnを入力した場合は、二つの文字として表示されます。実際に改行文字が含まれているのに次の行が見えない場合はUIの折り返しとOverflowを確認します。

## 1. Inspectorで複数行を入力する

TextArea属性を使うとInspector上で複数行を入力できます。Enterキーで実際の改行を追加します。

```csharp
using UnityEngine;
using UnityEngine.UI;

public class MultilineText : MonoBehaviour
{
    [SerializeField] Text textLine;
    [TextArea(2, 6)] public string content;
    void Start() => textLine.text = content;
}
```

![Inspectorで入力した複数行文字列の表示例](https://user-images.githubusercontent.com/40765022/207053534-bc1d5f65-1b2a-4ab9-8313-1c18ae703242.png)

## 2. スクリプトで複数行文字列を作る

System.Environment.NewLineはプラットフォームの一般的な改行を返します。`\n` はLFを明示的に追加します。どちらも多くのUI文字列に使用できます。

```csharp
textLine.text = "Front" + System.Environment.NewLine + "Back";
// Equivalent explicit LF:
textLine.text = "Front\nBack";
// Convert literal backslash-n sequences only when the input format requires it:
textLine.text = input.Replace("\\n", "\n");
```

![改行前と改行後の文字列を表示した例](https://user-images.githubusercontent.com/40765022/207053536-60d55666-f0dd-4f0b-b81e-b22b54244e41.png)

Replaceによる変換は、入力形式が意図的に文字としてのエスケープを保存している場合だけに使います。ファイルパスなど任意の文字列には適用しないようにします。

## 動作確認

テキストのRectTransform、折り返し、行間、Overflowを確認します。TextMeshProではTextの代わりにTMP_Textで同様に表示できます。文字列長や実際の改行文字があるかをログ確認し、UIの表示領域不足と入力文字列の問題を切り分けます。
