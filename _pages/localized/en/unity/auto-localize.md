---
layout: single
lang: en
locale: en-US
title: "Localize your Unity Android app name with language-specific resources"
excerpt: "Create localized app labels, Android resource qualifiers and validate the package in multiple languages."
description: "Create localized app labels, Android resource qualifiers and validate the package in multiple languages."
permalink: /en/unity/auto-localize/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-19
last_modified_at: 2027-01-01
---

## App label localization

A mobile app distributed internationally may need a localized launcher label and UI. This example changes the Android application name visible on the device; it does not translate scenes, in-app strings or store listings. The original article covers Android. On iOS, configure localized application display-name resources in the Xcode project or automate equivalent build configuration separately.

## 1. Prepare a resource file for each language

Make a strings.xml file for each target language with the same resource key and the intended translated value.

```xml
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">My Game</string>
</resources>
```

For example, replace "My Game" in the Japanese file with マイゲーム, and in the Korean file with 내 게임. Include a default values/strings.xml for devices that do not match a locale-specific directory.

```text
res/
  values/strings.xml
  values-en/strings.xml
  values-ko/strings.xml
  values-ja/strings.xml
  values-zh-rCN/strings.xml
  values-zh-rTW/strings.xml
```

![Language-specific directories](https://user-images.githubusercontent.com/40765022/208286790-aa434025-0ac3-4d4a-9ee9-d49edf9f38e0.png)

Place the language's strings.xml inside its directory.

![Language-specific XML resource files](https://user-images.githubusercontent.com/40765022/208286764-2657dafd-6a92-4e93-b8ff-ee0d57d03c0b.png)

## 2. Add the resources to the Android build

The original older Unity workflow places these subdirectories in Assets/Plugins/Android/res. Direct resource directories are not supported by every Unity version; for newer Gradle-based projects, package the resource directories in an Android library module or AAR in a supported plugin format, or use the existing project's supported Gradle customization.

![Original Android plugin location](https://user-images.githubusercontent.com/40765022/208286762-e693892c-f51b-43be-995f-2c0e7c3a9c44.png)

![Resource directory structure inside the Unity project](https://user-images.githubusercontent.com/40765022/208286763-3a7ad5bb-8b11-4cc2-a00b-abc0c61f2591.png)

Verify the merged AndroidManifest label references the intended resource, e.g. @string/app_name. Some Unity projects use @string/app_name or another generated key; use the actual merged label reference and avoid duplicating the same key within one resource configuration.

## 3. Test language behavior

Build and install on a test device. Switch system or supported app language between English, Korean, Japanese and Chinese variants and check the launcher display name. Check the default language as well. If the name does not change, inspect the merged resource files and manifest instead of repeatedly rebuilding the same source. For in-game UI use a localization system with translatable string tables, fonts and layout tests.
