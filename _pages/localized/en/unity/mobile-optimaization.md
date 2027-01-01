---
layout: single
lang: en
locale: en-US
title: "Unity mobile optimization: profile and improve real device performance"
excerpt: "A measured approach to frame rate, battery, graphics, scripts, physics, build size and profiling."
description: "A measured approach to frame rate, battery, graphics, scripts, physics, build size and profiling."
permalink: /en/unity/mobile-optimaization/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-06-20
last_modified_at: 2027-01-01
---

## Why mobile optimization matters

Mobile devices have thermal, memory, GPU and battery constraints. A stable frame rate and quick loading improve usability; reducing sustained CPU/GPU demand also helps battery life and limits thermal throttling. Establish a baseline on representative lower-end, middle-range and high-end devices.

At 60 fps the nominal frame budget is 16.67 ms. A slower-than-expected frame may be CPU-bound, GPU-bound or waiting on another subsystem. Measure before selecting a remedy.

## 1. Configure the project

* Choose the correct Android/iOS target and architecture in Player settings.
* Select supported graphics APIs, e.g. Vulkan or OpenGL ES on Android; compare the actual devices instead of assuming one API is always faster.
* Configure scalable quality levels and suitable render resolution. URP render scale can reduce pixel work but lowers image resolution.
* Choose the supported scripting backend (IL2CPP is appropriate and required for some targets), checking build time, startup and runtime performance.

## 2. Graphics and UI

| Resource | Optimization | Watch for |
|---|---|---|
| Textures | Platform compression, fewer unnecessary high-resolution maps, selective mipmaps | Compression artifacts, extra memory when CPU readability is enabled |
| Meshes | Reduce triangles where geometry does not affect visibility; use LODs | Silhouette quality and memory/culling costs |
| Shaders | Simpler materials, fewer expensive variants and effects | Required visual features and GPU limits |
| Lighting | Bake suitable lighting, limit expensive realtime lights and shadows | Lightmap size, shadow quality |
| Particles | Limit counts and fill screen coverage; reduce expensive transparent overdraw | CPU simulation and pixel cost |
| UI | Simplify layouts, measure Canvas rebuilds, avoid unnecessary updates | Accessibility, readable layouts and interaction |

## 3. Scripts and allocation

Cache component references, eliminate repeated searches, and move expensive operations out of frequent frame callbacks. Object pools reduce repeated creation and destruction, but oversized pools consume memory. Coroutine segmentation can distribute work across frames; coroutines still run on the main thread unless you explicitly arrange other execution. They are not a substitute for reducing total work.

Select efficient data structures, e.g. HashSet for membership checks and Dictionary for key lookup. Avoid needless per-frame allocation and string building. Track GC.Alloc and garbage-collection spikes instead of indiscriminately replacing code.

## 4. Physics

Use the Layer Collision Matrix to exclude irrelevant collision pairs. Choose simple colliders where sufficient; tune fixed timestep only after measuring both accuracy and workload. Avoid running frequent expensive spatial queries when a change-driven update would suffice.

## 5. Build size and loading

Remove genuinely unused assets and measure what is included in builds. AssetBundles or Addressables can separate optional content from initial delivery. StreamingAssets can provide direct file access for appropriately organized data, but merely placing assets in that folder does not automatically reduce loading or install size. Compression options trade build size, decompression cost and loading behavior. Test cold-start and scene-transition timings.

## 6. Profiling tools

Use Unity Profiler for CPU, GPU and memory analysis, Frame Debugger for render-event inspection, and target-device tools such as Xcode Instruments on iOS or Android Studio Profiler on Android. Measure release-representative builds and avoid interpreting Deep Profile's instrumented timings as normal user performance.

Record scene, hardware, settings, test duration, median and high-percentile frame times, memory, and temperature over a sustained session. Improve one bottleneck, repeat the same test and keep visual quality criteria fixed. This prevents trading a visible defect for a misleading benchmark gain.
