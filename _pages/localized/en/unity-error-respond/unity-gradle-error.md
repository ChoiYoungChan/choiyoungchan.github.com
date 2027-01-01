---
layout: single
lang: en
locale: en-US
title: "Unity Android Gradle build errors: diagnosis and fixes"
excerpt: "Find Gradle build failures involving versions, caches, SDK/JDK, R8, templates, signing, dependency conflicts and memory."
description: "Find Gradle build failures involving versions, caches, SDK/JDK, R8, templates, signing, dependency conflicts and memory."
permalink: /en/unity-error-respond/unity-gradle-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-12
last_modified_at: 2027-01-01
---

## Read the first cause

Unity wraps Android build failures in a generic Gradle error. The important information is the first causal exception in the Console or exported project's stack trace. Gather the Unity editor version, Android build target, JDK, Gradle, Android Gradle Plugin (AGP), and affected configuration.

```bash
./gradlew --version
./gradlew assembleRelease --stacktrace
./gradlew :launcher:dependencies --configuration releaseRuntimeClasspath
```

For Windows use gradlew.bat. Module names may differ. Make changes in your Unity Gradle templates or package configuration where practical, because the generated project is recreated during future builds.

## Cause-specific remedies

| Error category | Cause | Action |
|---|---|---|
| Gradle version mismatch | Wrapper and AGP are incompatible | Compare gradle-wrapper.properties, AGP and the Unity-supported version |
| Corrupt cache | Old or damaged dependencies | Stop Gradle; refresh dependencies; clear only affected caches if necessary |
| Android SDK/NDK/JDK mismatch | Toolchain outside Unity's supported combination | Prefer the bundled External Tools; confirm paths and versions in Project Settings |
| ProGuard/R8 | Invalid keep rule, missing class, bytecode incompatibility | Correct the reported rule or dependency; disable Minify temporarily to isolate, not as a permanent blanket fix |
| Network | Maven or wrapper download fails due to connectivity or proxy | Verify repository URL, TLS/proxy settings, and reachability |
| Heap space | Insufficient JVM heap for build tasks | Allocate a suitable heap subject to available RAM |
| Gradle template | Old custom template or missing placeholder | Compare against a clean project with the same Unity editor and migrate customizations |
| Keystore | Wrong key, path, alias or password | Check Android Publishing Settings; preserve the signing key |
| Firebase/AdMob | Conflicting or duplicate dependencies | Use compatible plugin versions; Force Resolve and inspect AAR duplication |
| Unsupported class-file major version | JVM/tool reads newer bytecode | Match JDK, Gradle and AGP versions or use compatible dependency |

## Concrete settings and commands

The Java home can be configured in gradle.properties if Unity requires a custom JDK path. Make sure this JDK is compatible rather than always choosing Java 11 or later. A documented heap setting for a workstation with sufficient free RAM might be:

```properties
org.gradle.jvmargs=-Xmx4096M
```

This requests a maximum heap of 4 GB; it does not guarantee that the build will fit and should not exceed practical RAM capacity. Close other memory-heavy programs when diagnosing heap issues.

For dependency refresh use:

```bash
./gradlew --stop
./gradlew --refresh-dependencies assembleDebug --stacktrace
```

A VPN or disabling the Gradle daemon does not generally repair a network failure. Only investigate the network route or process state if logs justify it. Do not change distributionUrl to the latest wrapper unless the AGP/Unity compatibility is known.

If using custom mainTemplate.gradle, regenerate a clean template in a temporary project and compare it rather than deleting the original without backup. Review Assets/Plugins/Android/proguard-user.txt if R8 reports invalid rules. Legacy android.enableR8 properties may no longer be supported.

For a published application, generating a brand-new keystore can prevent updates under the existing signing identity. Recover the required original signing material or follow the distribution platform's supported key-reset process, not a casual replacement.

## Confirm the fix

Use full stack traces, correct the first meaningful failure, then rebuild with the same original target. Test release builds as well as debug builds, especially when Minify is enabled. Keep the resolution and exact version combination in the project README.
