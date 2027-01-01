---
layout: single
lang: en
locale: en-US
title: "Unity Image.SetNativeSize: match UI dimensions to a Sprite"
excerpt: "Set the native sprite size in the Unity Inspector or C#, and account for pixels per unit and layout."
description: "Set the native sprite size in the Unity Inspector or C#, and account for pixels per unit and layout."
permalink: /en/unity/set_native_size/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-11
last_modified_at: 2027-01-01
---

## What Set Native Size does

A uGUI Image can have a RectTransform size different from the assigned Sprite, leading to stretched images or manual work for each imported asset. Set Native Size resizes the UI rectangle based on the sprite dimensions and the applicable pixels-per-unit conversion. The resulting on-screen pixels also depend on Canvas Scaler and display resolution.

## Use the Inspector

Assign a sprite to the Image component's Source Image field.

![Assign a Sprite in the Inspector](https://user-images.githubusercontent.com/40765022/206886182-273403ab-7ede-40e4-a6a9-b68aca3574db.png)

Click Set Native Size, typically below the Preserve Aspect control.

![Set Native Size button](https://user-images.githubusercontent.com/40765022/206886184-acfebbed-c42e-4281-b53b-87f886239b0a.png)

The RectTransform adjusts to the sprite's native size.

![Result after matching the native size](https://user-images.githubusercontent.com/40765022/206886186-ba7f8c16-1edc-4b48-a22b-e6dd377d60ad.png)

## Apply in C#

```csharp
using UnityEngine;
using UnityEngine.UI;

public class NativeSizeSample : MonoBehaviour
{
    [SerializeField] Image image;
    public void ApplySprite(Sprite sprite)
    {
        image.sprite = sprite;
        if (sprite != null) image.SetNativeSize();
    }
    void Start()
    {
        if (image.sprite != null) image.SetNativeSize();
    }
}
```

Call SetNativeSize after assigning a new sprite, rather than every Update. An Image controlled by a Layout Group or Content Size Fitter may be resized again by that system, so check the layout's constraints.

## Know the difference

* Set Native Size changes the rectangle.
* Preserve Aspect fits the sprite proportionally within the current rectangle.
* A Layout Group, Layout Element or Canvas Scaler implements responsive layout at a different level.

For example, a row of icons should usually retain a consistent rectangle and preserve aspect rather than individually resize to varied sprite sizes. Test your desired behavior at different screen resolutions and with sprites having different pixels-per-unit settings.
