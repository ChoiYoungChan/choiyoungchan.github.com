---
layout: single
lang: en
locale: en-US
title: "Assign many Sprites or GameObjects to a Unity Inspector array at once"
excerpt: "Lock the Inspector and drag selected compatible assets into a serialized array or list in one operation."
description: "Lock the Inspector and drag selected compatible assets into a serialized array or list in one operation."
permalink: /en/unity/multiselect-put-in-inspecter/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-01-19
last_modified_at: 2027-01-01
---

## Avoid assigning array elements one by one

Unity serializes references to compatible assets and components. For example, a private serialized Sprite array appears in the Inspector and allows multiple Sprite assets to be assigned.

```csharp
[SerializeField] private Sprite[] sprites;
```

![Serialized Sprite array in the Inspector](https://user-images.githubusercontent.com/40765022/211181182-4bd616c8-1f2a-4a26-8395-9d7a0969032d.png)

## Lock the Inspector

The lock icon at the upper right of the Inspector keeps the current object displayed even after other assets or scene objects are selected.

![The Inspector lock control](https://user-images.githubusercontent.com/40765022/211181181-f930e08c-fbbc-4eb4-9e06-ced5a44785fb.png)

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/multi_select_00.mp4" type="video/mp4"></video>

Select the GameObject or prefab that owns the array, then lock its Inspector. In the Project or Hierarchy, multi-select compatible objects (Shift for a range, Ctrl/Cmd for individual selections) and drag them together onto the array field.

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/multi_select_01.mp4" type="video/mp4"></video>

## Check the result

Expand the array to confirm the count, order, actual types, and that no null entries were inserted. If you intend to store components rather than GameObjects, the array type must match. Unlock the Inspector afterwards, and apply the prefab overrides only if they should be saved to the prefab asset.

This workflow also helps with serialized lists, icon libraries and scene references. For order-sensitive data such as animation frames, confirm the order explicitly; do not assume the editor will arrange a multi-selection in your intended sequence.
