---
layout: single
lang: en
locale: en-US
title: "Unity rich text: different font sizes in one line"
excerpt: "Use size and color tags to emphasize a number without creating extra text objects."
description: "Use size and color tags to emphasize a number without creating extra text objects."
permalink: /en/unity/text_size/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-11
last_modified_at: 2027-01-01
---

## Use inline size tags

A score or progress indicator may need to emphasize one number without changing all text. Creating two UI Text objects is one option; rich-text size tags are simpler when content should share the same line and layout.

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

Assign the Text component in the Inspector and ensure its Rich Text option is enabled. The example shows larger cleared-stage text followed by a smaller total count.

![Different font sizes on the same line](https://user-images.githubusercontent.com/40765022/206887717-5ab382e0-be64-4fcc-88c0-2fc82d12eea6.png)

## Combine color and size

Tags may be nested. Close the inner color tag before closing the size tag.

```csharp
resultText.text =
    $"<size=45><color=#FF00FFFF>{cleared}</color></size>" +
    $"<size=25>/{total}</size>";
```

![Using color and size together in one string](https://user-images.githubusercontent.com/40765022/206887719-8373b859-0259-4bcb-b19b-e9cdd8be465a.png)

## Notes

For TextMeshPro, assign a TMP_Text instead of the legacy UI Text and enable richText. Check the component's canvas and overflow settings: a larger substring may increase line height or clip if the rectangle is too small. Do not simply shrink the entire line to unreadable sizes to accommodate a long translation. Test different localized digits, labels and aspect ratios. Separate elements are useful when each must have its own alignment, layout or animation.
