---
layout: single
lang: en
locale: en-US
title: "Unity Inspector Debug Mode: inspect serialized component data"
excerpt: "Use Inspector Debug Mode alongside code breakpoints to investigate serialized fields and references."
description: "Use Inspector Debug Mode alongside code breakpoints to investigate serialized fields and references."
permalink: /en/unity/debug-mode/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-06-20
last_modified_at: 2027-01-01
---

## Two complementary debugging approaches

Visual Studio or VS Code breakpoints let you pause execution and inspect runtime state, call stacks and local variables. Unity's Inspector Debug Mode is different: it displays the underlying serialized fields of the selected Unity object rather than the normal custom Inspector presentation. It is useful when investigating hidden serialized settings, unexpected references or whether a custom editor is obscuring a field.

## Enable Inspector Debug Mode

1. Select the GameObject or asset you need to inspect and open the Inspector menu at the upper right.

![Open the Inspector menu](https://github.com/user-attachments/assets/d3543601-2c4c-429d-9125-5ce6649e0f99)

2. Select Debug instead of Normal.

![Select Debug mode](https://github.com/user-attachments/assets/5ff3a062-ea27-4d06-9d12-c6b0e6a669d0)

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/DebugMode.mp4" type="video/mp4"></video>

## What to look for

Compare the displayed serialized values with the normal Inspector. For example, if a prefab behavior differs across instances, inspect the referenced object and prefab overrides rather than assuming that the script is faulty. The mode does not expose every private runtime variable; an ordinary C# field that Unity does not serialize still requires code debugging or deliberate logging.

In Play mode, Inspector changes may be temporary. Editing internal serialized settings can also bypass the custom inspector's intended validation. Use the mode primarily for inspection, then make supported, deliberate edits in the normal Inspector or source. Restore Normal view afterward.
