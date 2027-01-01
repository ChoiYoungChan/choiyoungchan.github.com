---
layout: single
lang: en
locale: en-US
title: "Change Unity text color with hex codes, rich text and ColorUtility"
excerpt: "Use hex RGB/RGBA codes, inline rich text and ColorUtility to update legacy Text and TextMeshPro."
description: "Use hex RGB/RGBA codes, inline rich text and ColorUtility to update legacy Text and TextMeshPro."
permalink: /en/unity/color_code/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-11
last_modified_at: 2027-01-01
---

## Choose your color method

Unity text can be colored directly in the Inspector or dynamically through C#. A hex code expresses red, green, blue and optionally alpha as hexadecimal byte values: #FFFFFF is white, #000000 black, #FF0000 red, and #FF00FFFF is fully opaque magenta (RRGGBBAA).

Select a Text or TextMeshPro component in the Inspector, open its Color field and type the code into the Hex entry if your color picker provides one. That changes the entire component's color.

## Color only part of the string

For a progress UI such as 3/5, use a rich-text color tag with the legacy Text component's Rich Text option enabled.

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

![Rich text output showing colored progress count](https://user-images.githubusercontent.com/40765022/206886614-7da8f384-6c93-4f8d-863b-8cc9a84ca669.png)

The opening tag colors the stage count, and the closing tag restores the previous color. In an actual game replace the two test counts with the real values. Avoid passing arbitrary user input into rich-text markup without escaping or disabling rich text.

## Set the color of all text

ColorUtility.TryParseHtmlString converts a supported HTML hex color string into Unity's Color type, returning false on invalid input. Check that return value so invalid configuration is visible.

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

![Example of the entire text displayed using a parsed green color](https://user-images.githubusercontent.com/40765022/206888087-bcdbc7d6-07bb-48dc-98b5-25187d371a6f.png)

## TextMeshPro

Use the TMPro namespace and a TMP_Text, TextMeshProUGUI (Canvas text), or TextMeshPro (world-space text) reference instead of UnityEngine.UI.Text. Ensure richText is enabled if using inline markup. The ColorUtility method also works when assigning the component's color.

Check alpha values and background contrast in the Game View, not only the Inspector. Use a shared set of theme colors so progress, warning, and status colors remain consistent.

[Unity styled text documentation](https://docs.unity3d.com/Packages/com.unity.ugui@1.0/manual/StyledText.html)
