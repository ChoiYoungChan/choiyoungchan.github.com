---
layout: single
lang: en
locale: en-US
title: "Unity uGUI essentials: Canvas, RectTransform, Layout and rendering"
excerpt: "Build reliable screen and world-space UI using Unity's Canvas, scaler, anchors, pivots and component hierarchy."
description: "Build reliable screen and world-space UI using Unity's Canvas, scaler, anchors, pivots and component hierarchy."
permalink: /en/unity/ugui/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-06-20
last_modified_at: 2027-01-01
---

## What uGUI provides

Unity UI (uGUI) provides a GameObject-based interface system for designing 2D HUDs and 3D world-space panels. You can see layout changes in the Editor, organize components with layout groups, connect events to C# scripts, and extend the system with custom components. Common components include:

* RectTransform: position, dimensions and rotation relative to a parent.
* Image: displays a Sprite. Text or TextMeshPro: displays text.
* Button: dispatches clicks through the EventSystem.
* Slider and Scrollbar: controls with numeric values; Scrollbar is typically used with ScrollRect.

## Canvas and RectTransform

Create UI > Canvas through the Hierarchy context menu. Unity also creates a Canvas when a UI element is created in a scene without one. uGUI elements must be inside a suitable Canvas hierarchy.

![Canvas Inspector example](https://github.com/user-attachments/assets/69613d04-19df-4d4c-85c6-765a79e5196b)

Unlike an ordinary Transform, RectTransform defines a rectangle:
* **Anchors** specify positions relative to the parent rectangle; stretch anchors can adapt to resizing.
* **Anchored Position** is the pivot's position relative to the anchor reference point.
* **Pivot** defines the local normalized center for rotation and scaling. Moving it changes how transformations and resizing behave.

For example, anchor a score counter at the upper-right corner and give it a matching pivot, rather than placing it at a fixed pixel coordinate measured from the center.

## Canvas render modes

![Canvas render mode choices](https://github.com/user-attachments/assets/9e69eeb5-17e1-4537-b990-4dba8f01f7d3)

| Render Mode | Behavior |
|---|---|
| Screen Space - Overlay | UI is drawn over the scene, without a render camera; adapts to screen size |
| Screen Space - Camera | UI is drawn relative to a selected camera and plane distance; camera properties can affect placement and perspective |
| World Space | Canvas acts like an object in the world, with its rectangle and transform set in 3D space |

Use Overlay for most HUDs, Camera for integrating UI with camera-based effects or composition, and World Space for in-world signs and floating panels.

## Canvas Scaler

![Canvas Scaler Inspector](https://github.com/user-attachments/assets/4478eaa3-8d0a-476b-a9b4-20a05fc4b3e3)

Canvas Scaler controls the size and pixel density of UI under the Canvas.

* Constant Pixel Size: the same pixel dimensions regardless of resolution.
* Scale With Screen Size: UI scales relative to a reference resolution. Choose a suitable Match Width or Height setting and test aspect ratios.
* Constant Physical Size: attempts to maintain physical size using DPI, with a fallback when device DPI is unknown.

Layout groups and anchors are needed in addition to scaling. Test a portrait, landscape and ultrawide Game View, not just the reference resolution.

## Drawing order

![Canvas element hierarchy illustrating render order](https://github.com/user-attachments/assets/615f4773-c3f1-4ca7-b745-456cd876c4e7)

Within one canvas, later sibling UI elements are generally drawn after earlier ones. Nested canvases and sorting settings can override this. Change order by dragging siblings in the Hierarchy or through SetAsFirstSibling, SetAsLastSibling and SetSiblingIndex.

```csharp
using UnityEngine;
using UnityEngine.UI;

public class PanelOrder : MonoBehaviour
{
    [SerializeField] RectTransform panel;
    public void BringToFront() => panel.SetAsLastSibling();
    public void SendToBack() => panel.SetAsFirstSibling();
}
```

For interaction, ensure that the scene contains a suitable EventSystem, input module and Graphic Raycaster. If a visible button cannot receive a click, check whether another Graphic is blocking raycasts.

## Validation

Check UI at target resolutions, text overflow, safe areas and navigation. When performance suffers, profile Canvas rebuilds before dividing the hierarchy into more canvases.
