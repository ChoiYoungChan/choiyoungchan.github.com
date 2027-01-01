---
layout: single
lang: en
locale: en-US
title: "UE4 OpenLevel: map transitions, streaming and seamless travel"
excerpt: "Load a new map using Blueprint or C++, distinguish absolute travel options from multiplayer seamless travel."
description: "Load a new map using Blueprint or C++, distinguish absolute travel options from multiplayer seamless travel."
permalink: /en/ue4/openlevel/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-10-23
last_modified_at: 2027-01-01
---

## What OpenLevel does
UE4's UGameplayStatics::OpenLevel closes the current world and loads another level/map. It is useful for transitioning between stages, menus, or returning from a separate cutscene environment. It resembles switching a theater stage: most objects belonging to the previous world do not carry over automatically.

## Blueprint and C++ usage
In Blueprint, add Open Level (by Name) and connect a button or completion event to it. Set Level Name to an existing map. Expand advanced parameters to see Absolute and Options.

In C++:

~~~cpp
#include "Kismet/GameplayStatics.h"

// From an Actor or other valid world-context object:
UGameplayStatics::OpenLevel(
    this, FName("NewLevelName"), true,
    FString("Option1=Value1?Option2=Value2"));
~~~

The arguments are world context, level name, bAbsolute, and URL Options. bAbsolute controls whether existing travel options are reset; it does not enable seamless travel. Configure valid map names/package paths and include the target map in packaged build cooking settings. In editor, verify the map exists in Content Browser.

## Seamless travel in network games
For multiplayer transitions that preserve client connections, configure GameMode's bUseSeamlessTravel and use appropriate server travel (UWorld::ServerTravel). A transition map can reduce simultaneous world memory usage. Which actors carry over is determined by the travel framework and configuration; ordinary player transforms and arbitrary world state do not automatically survive all transitions. Explicitly design any information that must persist.

A smooth fade or loading UI is a separate presentation feature, not an automatic consequence of the bAbsolute argument or seamless travel. For singleplayer state across OpenLevel, use GameInstance for session state or SaveGame for durable data, then reconstruct world-specific objects.

## Level streaming versus OpenLevel
| Mechanism | Behavior | Useful for |
| --- | --- | --- |
| OpenLevel | Load a different world | Menu, new stage, separate map |
| Level streaming | Load/unload sublevels in the existing world | Large areas, partial environment changes |
| Seamless server travel | Transition network session between maps | Multiplayer map changes |

Choose the smallest mechanism that fits. Level streaming can avoid rebuilding an entire world when only one area changes, but requires explicit lifecycle management.

## Test
Try the map transition in Play in Editor and in a packaged build. If it fails only after packaging, investigate map cooking and exact naming. Preserve required state before the transition and inspect the newly created world's BeginPlay; test server/client travel separately for multiplayer projects.

[Epic travel documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/travelling-in-multiplayer-in-unreal-engine).
