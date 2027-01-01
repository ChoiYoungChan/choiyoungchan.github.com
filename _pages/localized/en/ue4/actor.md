---
layout: single
lang: en
locale: en-US
title: "UE4 Actor guide: components, spawning and gameplay events"
excerpt: "Understand Actors, Pawns and Characters; create Blueprint or C++ Actors and compose their behaviors."
description: "Understand Actors, Pawns and Characters; create Blueprint or C++ Actors and compose their behaviors."
permalink: /en/ue4/actor/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-08-13
last_modified_at: 2027-01-01
---

## 1. What is an Actor?
In Unreal Engine 4 an Actor represents a world object that can be placed or spawned: a character, prop, light or camera. Its root scene component carries location, rotation and scale when present. Actors provide a lifecycle and events, can combine components, and support inheritance. Not every UObject is an Actor.

## 2. Actor families
| Class | Role |
| --- | --- |
| Actor | Base class for world objects |
| Pawn | Actor that can be possessed by a controller |
| Character | Pawn with movement, capsule and skeletal-mesh support |
| PlayerController | Processes input and possesses a pawn |
| GameMode | Defines the rules of play; exists on the authority |
| HUD | Displays information for a player |

A Pawn need not move, and Character is only one kind of Pawn.

## 3. Create and compose
- In Content Browser, create Blueprint Class > Actor. Use Place Actors or drag the asset into a level.
- Add Static Mesh, collision or other components from the Components panel. In C++, create default subobjects in the constructor and attach scene components to a root.
- Implement reactions in Blueprint Event Graph or C++ callbacks: for example BeginPlay, component overlap or timers. Enable Tick only when genuinely needed.
- Communicate using a reference, a checked cast, an interface or a delegate. A direct cast requires the actual object to have the target type.

To spawn at runtime, use Spawn Actor From Class in Blueprint or UWorld::SpawnActor in C++, supply a transform and a class, and handle null when the spawn fails.

## 4. Examples
### Moving platform
1. Create an Actor Blueprint and add a Static Mesh.
2. Configure a Timeline node with a float curve from 0 to 1.
3. Use the curve value to interpolate between start and end locations.
4. Start and reverse the Timeline through events. Set platform collision and test the interaction with a Character.

### Player character
1. Create Character Blueprint, set its built-in Skeletal Mesh and choose the Animation Blueprint.
2. Configure legacy Action/Axis Mappings in Project Settings.
3. Bind movement and jump input in Event Graph or C++.
4. Set the appropriate GameMode default pawn or possess the placed instance. Test movement, collision and camera behavior in Play in Editor.

In UE5 projects using Enhanced Input, mapping contexts and input actions replace the legacy project-input setup; the Actor and component concepts remain.

## Practical guideline
Put reusable behaviors in components and keep class inheritance focused. Validate object references before access and use a level containing a single test Actor to isolate bugs. See Epic's [Actor documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/actors-in-unreal-engine).
