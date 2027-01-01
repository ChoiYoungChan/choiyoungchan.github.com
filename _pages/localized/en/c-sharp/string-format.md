---
layout: single
lang: en
locale: en-US
title: "C# string.Format: placeholders, number formatting and Unity UI"
excerpt: "Format values, select numeric culture and retain reusable stage-progress templates."
description: "Format values, select numeric culture and retain reusable stage-progress templates."
permalink: /en/c-sharp/string-format/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-07-07
last_modified_at: 2027-01-01
---

## Composite string formatting
string.Format inserts arguments into indexed placeholders: {0} is the first argument, {1} the second, and so forth. The format item can also specify alignment and format, such as {0,10:F2}. Reusing a template is useful for localized UI and logs.

## 1. Basic examples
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
The first two lines reproduce the greeting and multiple-argument example in the original article. The third produces 3/10. The numeric example demonstrates fixed decimals and percentage formatting; culture controls separators and symbols. For text written directly in source, interpolated strings often read more clearly.

## 2. Apply to Unity stage progress
![Unity Inspector showing a stage-progress template](https://github.com/ChoiYoungChan/choiyoungchan.github.com/assets/40765022/140f99e1-4dce-452f-a83b-4381559457ed)
Store {0}/{1} in the UI text and read the template once, before replacing it. Assign the formatted value when progress changes.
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
![Unity stage-progress counter after formatting](https://github.com/ChoiYoungChan/choiyoungchan.github.com/assets/40765022/edbb8592-7214-498e-a9d2-6495cc96037a)
The screenshots show the Inspector template and updated result. For TextMeshPro, use TMP_Text rather than the legacy uGUI Text component. Assign the field in the Inspector, keep the original template independent of displayed output, and refresh it when the user switches languages.

## 3. Verify edge cases
A malformed placeholder or missing argument throws FormatException. Escape literal braces by doubling each opening or closing brace. Test zero progress, full progress, translated templates and differing cultures. Use the current user culture for human-readable localized display and invariant culture for machine-readable values.
