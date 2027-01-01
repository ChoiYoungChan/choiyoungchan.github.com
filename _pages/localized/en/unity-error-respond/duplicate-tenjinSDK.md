---
layout: single
lang: en
locale: en-US
title: "Fix duplicate Tenjin SDK build errors in Unity"
excerpt: "Identify duplicate Android or iOS SDK artifacts, inspect Gradle dependencies, and resolve version conflicts."
description: "Identify duplicate Android or iOS SDK artifacts, inspect Gradle dependencies, and resolve version conflicts."
permalink: /en/unity-error-respond/duplicate-tenjinSDK/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-10
last_modified_at: 2027-01-01
---

## Why duplicate SDK errors occur

An Android build does not permit two libraries to define the same class. An iOS link step likewise fails if two object files export conflicting symbols. In Unity, the Tenjin SDK can arrive through an imported asset package, a direct AAR/JAR installation, or another plugin. The same dependency may consequently appear twice even if the Unity project contains only one visible Tenjin folder.

| Cause | What to inspect |
|---|---|
| Multiple imports | Assets containing old and new copies of the SDK |
| Platform plugin duplication | Assets/Plugins/Android and Assets/Plugins/iOS; AAR, JAR and framework files |
| Conflicting third-party plugins | Dependencies supplied by analytics and attribution tools, including Firebase or Adjust |
| Incompatible SDK versions | Supported Unity, Android and iOS build-tool versions |
| Gradle configuration | Repeated module declarations, Maven dependencies and custom Gradle templates |

## Diagnose before deleting files

1. Back up or commit the project and reproduce the error. Record the exact duplicated class or symbol from the build log.
2. Search the Project window for Tenjin and TenjinSDK. Compare versions and import sources. A repeated name alone does not prove that an artifact is redundant.
3. Inspect plugin import settings for Android and iOS. Confirm which plugins Unity includes for the current build target.
4. For an exported Android project, inspect the actual dependency tree instead of relying only on Assets. The application module name may differ between projects.

```bash
./gradlew :launcher:dependencies --configuration releaseRuntimeClasspath
./gradlew :launcher:dependencyInsight --dependency tenjin --configuration releaseRuntimeClasspath
```

On Windows use gradlew.bat. Search the output for the duplicated class's owning library. A Maven dependency and a manually copied AAR can contain the same classes.

## Resolve the conflict

* Retain exactly one supported installation of the SDK. Remove the confirmed redundant copy along with its matching Unity metadata where appropriate.
* Inspect the Android plugin folder and iOS frameworks. Do not remove unrelated dependencies simply because their names resemble Tenjin.
* If a different SDK brings a conflicting library, use compatible versions documented by the vendors. Ask the plugin vendor when it is unclear which owner supplies the dependency.
* When reinstalling, remove the old installation using its documented process before importing a compatible release. Keep project settings that must survive.
* Review dependencies in build.gradle and included modules in settings.gradle. When using a dependency resolver, inspect its generated artifacts and re-resolve after adjusting inputs.

Rebuild for each affected platform. Check that the error disappears and the intended attribution or analytics SDK initializes in a test build; a successful linker alone does not prove the runtime integration still functions.

## Prevention

Record plugin versions and installation sources in your project documentation. Prefer a single dependency-management path instead of combining manual AAR imports and remotely resolved dependencies. Test one SDK update at a time so a regression can be isolated.
