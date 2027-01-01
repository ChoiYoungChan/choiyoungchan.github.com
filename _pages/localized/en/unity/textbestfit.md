---
layout: single
lang: en
locale: en-US
title: "Automatically fit Unity text to its UI area: Best Fit and TMP auto sizing"
excerpt: "Fit text inside a RectTransform and test minimum font sizes, wrapping and localized layouts."
description: "Fit text inside a RectTransform and test minimum font sizes, wrapping and localized layouts."
permalink: /en/unity/textbestfit/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-11-20
last_modified_at: 2027-01-01
---

## Why automatic text sizing matters

Mobile screen dimensions and translated string lengths vary. Automatic fitting adjusts text size to the available RectTransform. In the older Unity UI Text component the option is called Best Fit. It searches for a size within its configured minimum and maximum that suits the text and available space.

## Configure Best Fit

Select the Text component, enable Best Fit, and enter appropriate Min Size and Max Size.

![Best Fit setting shown in the Text Inspector](https://github.com/user-attachments/assets/5fa5a895-16ea-4412-8e46-cd24ece41e43)

For example:

```csharp
using UnityEngine.UI;
Text label = GetComponent<Text>();
label.resizeTextForBestFit = true;
label.resizeTextMinSize = 14;
label.resizeTextMaxSize = 32;
```

Resize the rectangle or assign short and long sample labels to see the adjustment.

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/bestfit_01.mp4" type="video/mp4"></video>

## TextMeshPro equivalent

TextMeshPro uses Auto Size and a minimum/maximum font-size range. For example, set enableAutoSizing, fontSizeMin and fontSizeMax on TMP_Text. Confirm wrap, overflow and font settings. Automatically sizing text cannot overcome an arbitrarily small area, especially for complex multi-line content.

## Avoid common layout problems

Choose a minimum size that remains readable, test Korean, English and Japanese labels and ensure fallback fonts cover the required glyphs. Prefer flexible layout and wrapping for long content rather than making all text tiny. Frequent fitting for changing counters can create unnecessary layout work; reserve it for text whose length is genuinely variable.
