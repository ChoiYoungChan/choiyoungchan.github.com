---
layout: single
lang: en
locale: en-US
title: "Unity project stuck loading: a systematic recovery guide"
excerpt: "Diagnose asset imports, editor and license issues, packages, path problems and unavailable resources before rebuilding caches."
description: "Diagnose asset imports, editor and license issues, packages, path problems and unavailable resources before rebuilding caches."
permalink: /en/unity-error-respond/project-repeat-loading-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-06-05
last_modified_at: 2027-01-01
---

## Start with the symptom, not a reinstall

A Unity project can remain at the startup loading screen because it is importing assets, recompiling scripts, downloading packages, waiting for licensing, or blocked by a failing editor process. Long imports on a new project are not necessarily a hang. Look for progress in Editor.log, CPU/disk activity, and the import/package messages before terminating the process.

| Suspected cause | Observable evidence | Targeted action |
|---|---|---|
| Corrupt assets or metadata | Import errors naming a path, repeated import | Restore the asset and its .meta from version control; move a recent suspect out temporarily |
| Editor/Hub or license | Hub won't open other projects, licensing errors | Restart Hub, refresh or reactivate the license using Hub, repair the matching editor |
| Project settings or scripts | Compilation exceptions, incompatible API | Restore known-good settings or fix the first compiler error |
| Package dependency | Package Manager timeout or resolver error | Check internet/proxy, package manifest and lock file; restore compatible versions |
| Hardware/resources | Near-full disk, high swap, driver errors | Free disk space and RAM, close other applications, verify compatible graphics drivers |
| Path/Unity version | File access errors or opening after version change | Copy to a simple local path, use the editor version in ProjectVersion.txt |

## Recover in increasing order of disruption

1. Save logs and record the last visible operation. Close Unity and restart Hub; restart the computer if processes remain stuck.
2. Try a new empty project in the same editor. If it also fails, the environment, licensing or editor installation is likely involved.
3. Open the problematic project from a local folder with a short simple path, if path length or a legacy plugin is implicated.
4. If recent assets or scripts caused the issue, restore known-good copies on a backup branch. Keep .meta files so references and GUIDs are preserved.
5. For an import cache fault, close Unity and rename Library to Library.backup. Unity recreates Library from Assets and project settings when it reopens; the first load may be slow. Do not delete Assets, Packages or ProjectSettings.
6. Repair or reinstall the exact editor release using Hub if new projects also fail. If an error mentions licensing, use the Hub's official license controls rather than deleting system-wide license files that may affect other projects.
7. Use a clean backup or clone of the project to compare package resolution and settings. Do not reset all settings without identifying the effect.

## Where to inspect logs

Typical editor logs are in %LOCALAPPDATA%/Unity/Editor/Editor.log on Windows, ~/Library/Logs/Unity/Editor.log on macOS, or ~/.config/unity3d/Editor.log on Linux. The last repeated line and the first earlier exception are often the most useful. Keep a copy before reopening.

## Verify recovery

Reopen the project twice, allow imports to finish, check compile errors, load a representative scene and enter Play mode. If recovering after a Unity version change, test builds and plugin initialization before accepting the upgraded files. Keep your existing project backup until these checks pass.
