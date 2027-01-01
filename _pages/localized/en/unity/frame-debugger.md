---
layout: single
lang: en
locale: en-US
title: "Unity Frame Debugger: trace draw events and rendering problems"
excerpt: "Inspect draw order, materials, shaders, render targets and batching to diagnose visual errors and performance."
description: "Inspect draw order, materials, shaders, render targets and batching to diagnose visual errors and performance."
permalink: /en/unity/frame-debugger/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-06-20
last_modified_at: 2027-01-01
---

## What Frame Debugger does

The Frame Debugger captures the rendering work for a displayed frame so you can step through individual events, see the intermediate image and inspect render state. It helps identify where an object disappears, where a render target changes, and why extra draw commands occur. It is different from the Profiler's timing and sampling tools: rendering-event counts do not by themselves establish GPU time.

## Capture a frame

1. Open the target project and scene.
2. Select Window > Analysis > Frame Debugger.
3. Enable the debugger. The Editor captures the current rendered frame and permits stepwise inspection.

![Frame Debugger workflow: select an event, inspect intermediate output and examine details](/assets/images/localized/frame-debugger-workflow.svg)

*Conceptual workflow diagram, not an editor screenshot.*

The exact layout, target selection and object inspection controls depend on editor and render-pipeline version. Select a render event on the left and inspect details, including event hierarchy, material, shader/pass, textures and output attachment where available. Step between events to compare what changed. Select or locate the relevant scene object through supported event controls if available.

## Interpret events

| Detail | What it tells you |
|---|---|
| Draw event | Which geometry or object group is being rendered |
| Material and shader pass | Which rendering logic and properties were selected |
| Render target | The color/depth attachment where this pass writes |
| Render order and blending | Whether later draws overlap, blend with or obscure earlier content |
| Batch or instancing information | Why multiple objects may be grouped or separated |

## Practical investigations

### Too many draw events

Check repeated small objects and material changes. Identical meshes/materials may benefit from supported GPU instancing, while compatible SRP rendering can reduce CPU overhead through batching. Inspect whether different shader variants, per-object properties or render passes prevent the intended grouping. Verify actual performance in Profiler before deciding that every draw call is undesirable.

### Unexpected material or shader

Find the event that first draws the object. Confirm shader name, pass, material, textures and current render pipeline. Magenta often points to a missing or incompatible shader. If the object is missing entirely, compare camera culling mask, layer, clipping and renderer state.

### Transparent object appears in the wrong order

Step through opaque rendering, transparent drawing and UI. Check render queue, material Surface Type, blending and depth settings. Transparent sorting can be sensitive to object center and geometry. Do not force an arbitrary sorting order across the whole scene until you have isolated the conflicting objects.

## Validate

After changing one setting, capture the same view again and compare draw events and intermediate output. Pair the diagnostic with CPU/GPU Profiler timing on the target build. Disable Frame Debugger before measuring normal performance.
