---
layout: single
lang: en
locale: en-US
title: "Unity SerializeField: expose private data without making it public"
excerpt: "Understand supported serialization types, custom data classes, collections and the difference between scene and runtime data."
description: "Understand supported serialization types, custom data classes, collections and the difference between scene and runtime data."
permalink: /en/unity-code/serializefield/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-02-15
last_modified_at: 2027-01-01
---

## SerializeField

SerializeField tells Unity to serialize a supported private field and normally display it in the Inspector. It allows editing project data without making the field public to every other script. Values become part of serialized scenes, prefabs or assets, whereas runtime changes are not automatically persistent save-game data.

## Supported fields

Unity can serialize non-static, non-const, non-readonly fields of supported types. Common examples are numbers, strings, enums, Vector3, GameObject and other UnityEngine.Object references. Serializable plain C# classes and supported arrays/List<T> can also be used. Dictionary, HashSet and nested containers are not normally supported by standard Unity serialization. Properties are not ordinary serialized fields; [field: SerializeField] on a supported auto-property's backing field is a separate technique.

## Example

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class ItemDefinition
{
    public string name;
    public int price;
    public float weight;
}

public class SerializeFieldExample : MonoBehaviour
{
    [SerializeField, Range(0, 100)] private int playerHealth = 100;
    [SerializeField] private float speed = 5f;
    [SerializeField] private string playerName = "Hero";
    [SerializeField] private ItemDefinition equippedItem;
    [SerializeField] private ItemDefinition[] inventory;
    [SerializeField] private List<ItemDefinition> itemList;

    private Dictionary<string, int> itemMap;

    void Awake()
    {
        itemMap = new Dictionary<string, int>
        {
            { "Potion", 10 },
            { "Key", 7 }
        };
        Debug.Log($"Player: {playerName}, Health: {playerHealth}");
        if (equippedItem != null)
            Debug.Log($"Equipped: {equippedItem.name}");
    }
}
```

Configure the private fields in the Inspector and save the scene or prefab. The ItemDefinition data class uses Serializable to allow Unity to serialize its supported fields. Dictionary remains runtime data and is initialized in Awake. Unity Object references are serialized differently from plain C# values; shared identity in complex graphs may need SerializeReference or a separate asset-based design.

## Advantages and limitations

Serialization preserves editable design data and encapsulation at the C# access-control level, but Inspector changes can bypass setters. Validate ranges and required references at initialization or OnValidate where appropriate. Range controls the Inspector UI, not every possible runtime assignment.

Expose only fields designers actually need rather than making the Inspector a dump of internal runtime state. Avoid unsupported circular or nested data graphs, or implement an explicit supported serialization representation. Test save/reopen and prefab instantiation. If a field's value unexpectedly resets, distinguish Unity serialization eligibility, prefab overrides and runtime assignments.
