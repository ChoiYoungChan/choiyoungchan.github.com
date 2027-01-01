---
layout: single
lang: en
locale: en-US
title: "Unity unsupported class version number: recover the Android build"
excerpt: "Distinguish Java bytecode incompatibility from a Unity startup hang and repair the affected build toolchain."
description: "Distinguish Java bytecode incompatibility from a Unity startup hang and repair the affected build toolchain."
permalink: /en/unity-error-respond/unsupported-class-version-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-03-05
last_modified_at: 2027-01-01
---

## Separate two failure modes

An unsupported Java class version during an Android build and a Unity project stuck at startup may both stop development, but they are not the same error. The original troubleshooting notes discussed editor loading, so this edition first addresses the build error named in the title and then keeps the editor recovery guidance.

## Java class-file version mismatch

A Java compiler emits bytecode with a class-file major version. A JVM or class parser that cannot understand that version raises an unsupported class version error. Java 8 uses major version 52, Java 11 uses 55, Java 17 uses 61, and Java 21 uses 65.

For an exported Gradle project:

```bash
./gradlew --version
./gradlew assembleDebug --stacktrace
```

Use gradlew.bat on Windows. Check the JVM used by Gradle, the version mentioned in the exception, and which dependency or plugin is being read.

* If a JVM fails to launch the class, choose a supported JVM that can read the class or a dependency compiled for the supported version.
* If Gradle, AGP, D8 or R8 cannot parse the bytecode, the JDK alone may not fix it. Select a mutually compatible Unity, JDK, Gradle and AGP combination.
* Start with Unity's External Tools bundled toolchain where possible. Do not blindly replace the wrapper or every dependency.
* Inspect manually imported libraries and duplicate packages. Update one dependency at a time, then build again.

## If the editor is actually stuck loading

Look at Editor.log and determine whether assets, a script, package downloads or licensing are blocking startup. Restart Unity and Hub, then the machine if needed. Open an empty project in the same editor to isolate the installation. For an import fault, close Unity and rename the generated Library directory so Unity can rebuild it; keep original Assets, Packages and ProjectSettings. Restore recently changed assets and their metadata from a backup of the project.

Verify Hub licensing using its normal controls if logs point to that problem. Check package compatibility, your network, disk capacity, memory and graphics drivers. If the project path is too long or a legacy plugin fails on non-ASCII paths, try a backup copy in a shorter path. Use the Unity version specified by ProjectVersion.txt or a supported migration path.

## Verification

For a build failure, run the same Gradle target again and confirm the original class error is gone, then build on the target platform. For a loading failure, open the project twice, enter Play mode and check the Console.

Avoid unrelated project setting resets or full cache deletion unless the evidence points to them. The more narrowly a fix targets the actual failure, the easier it is to confirm and reproduce.
