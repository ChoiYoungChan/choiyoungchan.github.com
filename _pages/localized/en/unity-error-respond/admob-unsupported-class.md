---
layout: single
lang: en
locale: en-US
title: "AdMob on Unity: resolving unsupported Java class versions"
excerpt: "Trace Java class-file errors through JDK, Gradle, Android Gradle Plugin and dependency compatibility."
description: "Trace Java class-file errors through JDK, Gradle, Android Gradle Plugin and dependency compatibility."
permalink: /en/unity-error-respond/admob-unsupported-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-03-21
last_modified_at: 2027-01-01
---

## Why the AdMob build fails

The error "Unsupported class version number" indicates that a Java class was compiled for a version that a JVM or bytecode-processing tool cannot understand. AdMob and other Android plugins may bring dependencies compiled with a newer JDK. Unity's embedded JDK is tied to its editor release; simply installing the newest JDK is not necessarily a solution.

| Class file major version | Java release |
|---|---|
| 52 | 8 |
| 55 | 11 |
| 61 | 17 |
| 65 | 21 |

Other contributing conditions include a Gradle/Android Gradle Plugin (AGP) mismatch, missing Android SDK platforms, an insufficient compile SDK, or older D8/R8 bytecode processors.

## Identify the tool version

Export an Android Gradle project, or locate the generated project. Run the wrapper from that project directory:

```bash
./gradlew --version
./gradlew assembleDebug --stacktrace
./gradlew :launcher:dependencies --configuration debugRuntimeClasspath
```

On Windows use gradlew.bat. Read the first causal exception, the actual JVM path, and the dependency producing the unsupported class. Gradle can use a different JVM from the Java executable on your shell PATH.

## Align the JDK and Gradle versions

In Unity, open Edit > Preferences > External Tools. The bundled JDK, Gradle, SDK and NDK are the best starting point. If a plugin requires a newer toolchain, choose a Unity version supporting that toolchain or choose a documented compatible plugin version. If a custom JDK is required, configure External Tools or gradle.properties:

```properties
org.gradle.java.home=C:/Program Files/Java/jdk-11
```

This example is illustrative: select the JDK actually required by the Gradle/AGP combination. Likewise, an older project may contain a wrapper file like:

```properties
distributionUrl=https\://services.gradle.org/distributions/gradle-7.5-all.zip
```

Do not independently change Gradle, the AGP classpath, and the JDK to their newest releases; consult the release's compatibility matrix. The Android SDK/API level (for example compileSdkVersion 31 in older builds) is a separate setting from the Java class-file version. Select an SDK platform meeting your plugin and distribution requirements.

## R8 and ProGuard

R8 optimizes and shrinks Android application code. If the build failure specifically concerns missing classes or reflective access after shrinking, inspect the dependency's consumer rules and the project's proguard-user.txt. A minimal keep rule for your reflected entry point is preferable to keeping all Google or Unity classes, since blanket rules increase size and may hide the underlying error.

A Java class-version error during Gradle initialization or dexing is not fixed by a keep rule. Align the toolchain first.

## Clean stale state and refresh dependencies

* In the External Dependency Manager, run Android Resolver > Force Resolve where available and inspect duplicates.
* Close Unity before cleaning its generated Temp or Library cache. Keep Assets, ProjectSettings and Packages intact and expect cache regeneration to take time.
* Prefer the wrapper's --refresh-dependencies option over deleting all of ~/.gradle/caches. Consider clearing only confirmed corrupt dependency artifacts after stopping Gradle.

Rebuild a development APK/AAB and initialize the AdMob SDK using a test ad unit. Confirm both the build and runtime ad loading before distributing.
