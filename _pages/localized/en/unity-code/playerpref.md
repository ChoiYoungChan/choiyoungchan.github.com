---
layout: single
lang: en
locale: en-US
title: "Save and load small Unity settings with PlayerPrefs"
excerpt: "Store int, float and string values, provide defaults, and reset individual keys without erasing unrelated settings."
description: "Store int, float and string values, provide defaults, and reset individual keys without erasing unrelated settings."
permalink: /en/unity-code/playerpref/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-23
last_modified_at: 2027-01-01
---

## When to use PlayerPrefs

PlayerPrefs stores simple local application settings between sessions. Common examples are sound volume, selected options and small progress indicators. It supports int, float and string. It is not encrypted storage and should not be relied on for authoritative purchases, real-money value, secrets or complex save data.

## Set and save values

Use a different descriptive key for each field. Reusing the same key for multiple data types can cause confusing results.

```csharp
PlayerPrefs.SetInt("progress.stage", 4);
PlayerPrefs.SetFloat("audio.volume", 0.75f);
PlayerPrefs.SetString("profile.name", "Player");
PlayerPrefs.Save();
```

Save writes modified preferences to persistent storage, which can interrupt gameplay on some platforms. Call it at sensible save points rather than every frame.

## Restore values and defaults

```csharp
int stage = PlayerPrefs.GetInt("progress.stage", 1);
float volume = PlayerPrefs.GetFloat("audio.volume", 1f);
string name = PlayerPrefs.GetString("profile.name", "Player");
if (PlayerPrefs.HasKey("progress.stage"))
    Debug.Log($"Stage: {stage}");
```

Choose defaults that make sense on a clean installation. HasKey distinguishes an absent setting from one saved with a default value. Use a small central collection of key constants and a versioning/migration strategy when renaming keys.

## Remove saved preferences

```csharp
PlayerPrefs.DeleteKey("progress.stage");
PlayerPrefs.Save();
// For an explicit complete reset only:
// PlayerPrefs.DeleteAll();
// PlayerPrefs.Save();
```

DeleteKey removes only the specified key. DeleteAll removes all preferences for that application; reserve it for an explicit reset operation. Historical Unity editors provide Edit > Clear All PlayerPrefs, as shown below in Unity 2021.3.8f1. Its menu location can vary.

![Unity Editor menu for clearing PlayerPrefs](https://user-images.githubusercontent.com/40765022/209464806-acec0f19-3f76-4d93-8d63-dfd052b5d26d.png)

## Test

Set and save three distinct values, close and reopen the application, and verify they are loaded. Delete only progress.stage and verify the audio volume and name remain. Complex data is better stored in a structured save file; for rights or balances, validate the data using the authoritative server.
