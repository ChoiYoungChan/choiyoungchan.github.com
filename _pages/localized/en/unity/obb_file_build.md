---
layout: single
lang: en
locale: en-US
title: "Unity legacy Android APK + OBB builds: when and how to split assets"
excerpt: "Use Split Application Binary for legacy APK expansion files, and distinguish the workflow from Android App Bundles."
description: "Use Split Application Binary for legacy APK expansion files, and distinguish the workflow from Android App Bundles."
permalink: /en/unity/obb_file_build/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-13
last_modified_at: 2027-01-01
---

## Background

Android games can be too large for a platform's application-download limit. Historically, Google Play allowed an APK plus expansion files (OBB) so a large set of game assets could be downloaded separately. The original 2022 demonstration discusses an APK around 100 MB, but limits and permitted distribution formats depend on the store and delivery type. Do not assume that old limit applies to today's AAB.

OBB is a legacy expansion-file workflow. For newer Play applications, Android App Bundles and Play Asset Delivery are usually the applicable design. AssetBundles and separately downloaded content may also be suitable depending on requirements.

[Android expansion-file documentation](https://developer.android.com/google/play/expansion-files)

## Legacy Unity build procedure

1. Open Player Settings, select Android and expand Publishing Settings.

![Open Player Settings](https://user-images.githubusercontent.com/40765022/184476664-c7f6b801-c3c8-4e71-a6d9-8a51ccac012d.png)

![Android publishing settings panel](https://user-images.githubusercontent.com/40765022/184476665-6247457a-f5ac-43fe-aef3-f35eeacedb68.png)

2. If supported by the installed Unity release and APK output mode, enable Split Application Binary.

![Split Application Binary option](https://user-images.githubusercontent.com/40765022/184476666-a8fa723a-450e-4447-8d11-bc4b9703510a.png)

3. Build the APK and the expansion data file. The exact generated filenames depend on Unity and Android package/version configuration. Keep the APK and corresponding OBB from the same build together.

## Validate the split build

Install through your intended legacy distribution path and test on a clean device. Verify the game loads scenes and resources that were moved out of the base APK, handles the required download, and does not retain an old mismatched expansion file on update. A successful export alone does not prove delivery works. For an AAB workflow, check the asset-delivery configuration and test through the intended bundle distribution mechanism instead.

Store policy and technology change over time; always consult the platform's documentation when planning a real release.
