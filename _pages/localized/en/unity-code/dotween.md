---
layout: single
lang: en
locale: en-US
title: "Unity DOTween: animate transforms, colors, UI and sequences"
excerpt: "Use DOTween's shortcut methods, easing, sequences and lifecycle management for responsive Unity animations."
description: "Use DOTween's shortcut methods, easing, sequences and lifecycle management for responsive Unity animations."
permalink: /en/unity-code/dotween/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-02-15
last_modified_at: 2027-01-01
---

## Overview
Tweening interpolates a property from a starting value to an ending value over time, such as position, rotation, scale, material color or UI opacity. DOTween provides a code-based API for these animations, avoiding repeated manual interpolation scripts.

## Features and strengths
- Concise chainable API for transform, material, text and UI values.
- Start delay, duration, repeat loops, easing, callbacks and playback control.
- Sequences that combine operations serially or in parallel.
- Scaled or independent update modes, useful for UI that should animate while gameplay is paused.
- Optimized implementation and extensive documentation/community resources. Performance still depends on active tween count, callbacks and allocations; measure rather than assuming zero impact.

## Installation and shortcuts
Import DOTween from its official package, complete the setup tool for needed modules and add using DG.Tweening. DOTween initializes automatically with defaults when needed; DOTween.Init allows explicit configuration.

~~~csharp
using UnityEngine;
using DG.Tweening;

// In a MonoBehaviour method:
transform.DOMove(new Vector3(10, 0, 0), 1f);
transform.DORotate(new Vector3(0, 180, 0), 1f);
transform.DOScale(Vector3.one * 2f, 1f);

// Renderer material instance color; manage material lifetime separately.
GetComponent<Renderer>().material.DOColor(Color.red, 1f);

// CanvasGroup field assigned through Inspector:
canvasGroup.DOFade(0f, 1f);
~~~

DOMove uses a world-space target position: (10,0,0), not an increment of ten units. DOLocalMove uses local coordinates. DORotate sets a target Euler rotation and DOScale sets an absolute target scale, not always twice the current scale. DOColor changes the selected Material property and CanvasGroup.DOFade changes alpha. A renderer's material property can instantiate a material, so cache/manage it if repeated access is expected. UI integration requires the corresponding DOTween module.

## Sequence and easing
Append schedules after previous operations; Join starts alongside the previous appended entry. SetEase controls interpolation progress. OutBack overshoots before settling; Linear is useful for uniform speed.

~~~csharp
using UnityEngine;
using DG.Tweening;

public class PanelAnimation : MonoBehaviour
{
    [SerializeField] CanvasGroup canvasGroup;
    private Sequence animation;

    public void Show()
    {
        animation?.Kill();
        canvasGroup.alpha = 0f;
        transform.localScale = Vector3.one * 0.9f;
        animation = DOTween.Sequence()
            .Append(canvasGroup.DOFade(1f, 0.25f))
            .Join(transform.DOScale(1f, 0.25f).SetEase(Ease.OutBack))
            .SetUpdate(true)
            .SetLink(gameObject);
    }
    void OnDisable()
    {
        animation?.Kill();
        animation = null;
    }
}
~~~

Here the fade and scale play together; repeated Show cancels the previous sequence. SetUpdate(true) makes the sequence independent of Unity's timeScale, useful for pause-menu UI. This should be chosen intentionally, since an unscaled animation may finish while gameplay timers remain paused.

## Lifetime and troubleshooting
A normal completed tween often auto-kills, but long-lived, looping, disabled or replaced operations need proper ownership. Kill stored tween/sequence references when superseded, or use SetLink for associated GameObject cleanup. Do not assume child-tween links inside a sequence manage the whole parent sequence. Clear/reconfigure tweens only where needed; avoid killing unrelated animations.

Do not start a new tween every Update unless intentional: input events and state transitions are better entry points. If a tween does not run, check setup/module availability, whether its target exists and whether scaled time is zero. Verify world vs local coordinates, the actual target property, and concurrent tweens writing the same value.

[DOTween official documentation](https://dotween.demigiant.com/documentation.php).
