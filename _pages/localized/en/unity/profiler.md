---
layout: single
lang: en
locale: en-US
title: "How to use the Unity Profiler to diagnose performance bottlenecks"
excerpt: "Record frames, inspect CPU/GPU/memory time and validate an optimization rather than guessing."
description: "Record frames, inspect CPU/GPU/memory time and validate an optimization rather than guessing."
permalink: /en/unity/profiler/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-11
last_modified_at: 2027-01-01
---

## Why measure first?

Performance problems are difficult when the cause is unknown. The Profiler helps identify frame time, script call counts, rendering, physics, memory allocation and other activity. It measures the sampled execution; it does not calculate theoretical algorithmic complexity.

At 60 fps the nominal frame budget is about 16.67 ms, and at 30 fps about 33.33 ms. A recurring CPU or GPU bottleneck and an occasional allocation spike need different remedies.

## Open and record

Open Window > Analysis > Profiler. The original screenshots use Unity 2021.3.8, so the menu layout may differ in another editor release.

![Opening the Profiler window](https://user-images.githubusercontent.com/40765022/207870293-3eb06bd6-2e37-4787-9e86-62d9b6a987a0.png)

Select the target in Profiler, enable the red Record button and enter Play mode or connect to a Development Build on the target device. Let the relevant workload run.

![Record button and gameplay samples](https://user-images.githubusercontent.com/40765022/207870305-8c2db652-de73-40e4-a91c-0aab04a2d426.png)

## Inspect the problem frame

Pick a frame with a noticeable peak and compare it with a normal frame. The highest peak is a useful lead but may be a startup or capture artifact.

![High frame-time peak in the recorded chart](https://user-images.githubusercontent.com/40765022/207870299-e1f59d5a-2beb-47da-b775-e35b31f47b03.png)

Use CPU Usage Timeline to examine main/worker threads or Hierarchy to inspect total and self time. Check the selected frame's Rendering, Physics and Memory modules to narrow the cause.

![Detailed sample for the selected frame](https://user-images.githubusercontent.com/40765022/207870309-8e68abf1-eea3-45e7-8d7e-f7127ab88229.png)

* A costly method: inspect its caller and call count; avoid repeated work.
* GC.Alloc spikes: inspect allocation sites, buffering and object lifetime.
* Rendering/GPU bottleneck: check render events, overdraw, draw calls and GPU timing where supported.
* Physics bottleneck: look at collider complexity, timestep and active pairs.

## Verify optimization

Record a baseline in reproducible gameplay, change one cause, and record again with the same device, scene, duration and settings. Compare typical frame time and high percentiles, not just a single best frame. Avoid treating Deep Profile results as release timing, because detailed instrumentation adds overhead. Profile on a realistic target build, not exclusively in the Editor.

[Unity Profiler Window documentation (historical Korean version)](https://docs.unity3d.com/kr/2018.4/Manual/ProfilerWindow.html)
