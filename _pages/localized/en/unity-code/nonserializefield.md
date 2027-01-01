---
layout: single
lang: en
locale: en-US
title: "Unity NonSerialized: keep runtime-only fields out of scene data"
excerpt: "Compare NonSerialized and SerializeField for cached values, scene persistence and runtime initialization."
description: "Compare NonSerialized and SerializeField for cached values, scene persistence and runtime initialization."
permalink: /en/unity-code/nonserializefield/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-02-20
last_modified_at: 2027-01-01
---

## NonSerialized

Unity normally serializes supported public fields and private fields explicitly marked SerializeField. Mark a field [NonSerialized] (from System) to expressly exclude it. This is useful for computed state, temporary references and caches that should not become scene or prefab design data.

A nonserialized field is not hidden from other C# code merely because it is absent from the Inspector. It is not an access-control or encryption mechanism. Private fields without SerializeField ordinarily do not need the attribute for scene persistence.

## Example

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class PlayerStats
{
    public int health;
    public int mana;
}

public class NonSerializedExample : MonoBehaviour
{
    [SerializeField] private PlayerStats stats;
    [NonSerialized] public int runtimeOnlyData;
    private Dictionary<string, int> cachedValues;
    private int privateData;

    void Awake()
    {
        runtimeOnlyData = 42;
        privateData = 1;
        cachedValues = new Dictionary<string, int>
        {
            { "HealthPotion", 3 },
            { "ManaPotion", 5 }
        };
    }

    public void ShowPotionCount()
    {
        if (cachedValues.TryGetValue("HealthPotion", out int value))
            Debug.Log($"Health Potion Count: {value}");
    }
}
```

The stats field is editable serialized design data. runtimeOnlyData is public for this example, but deliberately excluded from serialized state. Dictionary is not supported by standard Unity serialization and is reconstructed at runtime. privateData remains an ordinary private field. The example logs on demand rather than every Update.

## SerializeField versus NonSerialized

![Comparison diagram of the two attributes](https://github.com/user-attachments/assets/85ef6926-582d-4f1d-ac13-819c50971d81)

| Attribute | Purpose |
|---|---|
| SerializeField | Include a supported private field in Unity serialization; normally show it in the Inspector |
| NonSerialized | Exclude an otherwise serialized field |
| HideInInspector | Hide a serialized field from the regular Inspector without removing it from serialized storage |

The exclusion reduces unnecessary saved data, but nonserialized values must be rebuilt as appropriate after loading or initialization. Static or readonly fields and unsupported types such as ordinary Dictionary and HashSet are not usually serialized by Unity regardless of this attribute.

## Verification and lifecycle

Set stats in the Inspector, save and reopen the scene, and confirm its values remain. Enter Play mode and call ShowPotionCount. Confirm runtime values initialize again when appropriate. For projects using modified Enter Play Mode options or script reload behavior, do not assume all runtime state resets in exactly the same way. Explicitly define initialization and ownership. Use a separate save system when runtime data must survive application restarts.
