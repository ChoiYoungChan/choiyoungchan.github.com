---
layout: single
lang: en
locale: en-US
title: "Remove an Unreal Engine C++ class without leaving stale references"
excerpt: "Check dependencies, remove the source, regenerate project files and rebuild without losing project data."
description: "Check dependencies, remove the source, regenerate project files and rebuild without losing project data."
permalink: /en/ue4/remove-cpp-file/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-20
last_modified_at: 2027-01-01
---

## Before removing a C++ class
An Unreal project can accumulate obsolete or mistakenly created classes. The Content Browser is not a general-purpose C++ source editor. Removing files directly may be necessary, but a reflected UCLASS can be referenced by Blueprint assets, maps or other native code even if a search for the file name finds nothing.

1. Commit or back up the current working state, including assets and configuration.
2. Search for includes, class references, inheritance and Blueprint/level references. Use Reference Viewer for related assets and migrate children or placed instances to a replacement when needed.
3. Close Unreal Editor and the IDE so no current process is using generated artifacts or rebuilding the files.

## Remove and regenerate
1. Open the project directory and find the intended .cpp and .h under Source. Remove only the class that is no longer referenced.
2. Update source references, includes or build/module settings that explicitly depend on it.
3. If stale generated files cause errors, remove project-local generated Binaries and Intermediate, and optionally .vs if its cache is corrupt. Do not treat every folder named Binaries as disposable: prebuilt plugin components may be needed. Do not delete Saved indiscriminately; it may contain autosaves, logs, local config and other data. Preserve Content, Config, Plugins and Source.
4. On Windows right-click the .uproject and select Generate Visual Studio project files (or use the project's supported generation command).
5. Open the solution and build the project Editor target using the intended engine version. Launch the .uproject after a successful build.

## Diagnosing problems
Compiler errors referring to the removed header usually indicate a missed include. Unreal Header Tool errors may indicate a reflection or inheritance reference. Blueprint load warnings can signal a missing native parent; reopen and repair affected assets or restore the class from version control before migrating them properly.

If the Editor seems unstable, close it, ensure your source changes are coherent, regenerate only the relevant build outputs and rebuild. Check a representative level, Blueprint compile status and a packaged test if the class was part of runtime behavior.

## Recovery
Git helps inspect the exact removed files and restore them from a known commit when needed. Check git status and diff before committing the deletion. Do not delete broad directories to mask a source error: the clean compile and successful asset load are the meaningful checks.

For more details consult [Unreal Engine documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-cpp-programming-tutorials).
