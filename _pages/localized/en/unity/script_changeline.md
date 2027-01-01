---
layout: single
lang: en
locale: en-US
title: "Unity strings and multiline UI text: newline, TextArea and escaping"
excerpt: "Display multiline text entered in the Inspector or generated at runtime, and diagnose literal escape sequences."
description: "Display multiline text entered in the Inspector or generated at runtime, and diagnose literal escape sequences."
permalink: /en/unity/script_changeline/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-12
last_modified_at: 2027-01-01
---

## Why a newline may not appear

The C# string escape sequence `\n` normally works in Unity text. The common mistake is a different representation: `\\n` in a C# literal, or typing backslash and n into an Inspector field, yields two visible characters. Also check the UI component's wrapping and overflow settings if a real newline is present but the second line is not visible.

## 1. Enter multiline content in the Inspector

Use the TextArea attribute to expose a multiline string field. Enter a real newline by pressing Enter inside the Inspector.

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

![Multiline text entered in the Inspector and displayed by Unity](https://user-images.githubusercontent.com/40765022/207053534-bc1d5f65-1b2a-4ab9-8313-1c18ae703242.png)

## 2. Build a multiline string at runtime

System.Environment.NewLine returns the platform's conventional newline; `\n` explicitly inserts an LF. Both are suitable for many UI strings.

```csharp
textLine.text = "Front" + System.Environment.NewLine + "Back";
// Equivalent explicit LF:
textLine.text = "Front\nBack";
// Convert literal backslash-n sequences only when the input format requires it:
textLine.text = input.Replace("\\n", "\n");
```

![Output showing text before and after a line break](https://user-images.githubusercontent.com/40765022/207053536-60d55666-f0dd-4f0b-b81e-b22b54244e41.png)

Use the Replace operation only for external text formats that deliberately store literal escape sequences, and not for arbitrary strings such as file paths.

## Validate

Check the rendered text component's RectTransform, wrapping, line spacing and overflow. For TextMeshPro, use TMP_Text instead of Text and inspect the same content. Log the string's length or check whether it contains the actual newline character to distinguish missing UI space from incorrect string encoding.
