---
layout: single
lang: en
locale: en-US
title: "Unity ScriptableObject: reusable assets, data and prefabs"
excerpt: "Create and reference ScriptableObject assets and distinguish shared data from instantiated GameObjects."
description: "Create and reference ScriptableObject assets and distinguish shared data from instantiated GameObjects."
permalink: /en/unity/scriptable_object/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-10-15
last_modified_at: 2027-01-01
---

## ScriptableObject basics

A ScriptableObject is a Unity object that can represent reusable data independent of a GameObject. It is typically managed as a project asset and edited through the Inspector. Game settings, item definitions, character base statistics and level descriptors are natural uses.

[Unity ScriptableObject manual](https://docs.unity3d.com/kr/2022.3/Manual/class-ScriptableObject.html)

### Advantages and limitations

One asset can be referenced by many components, reducing duplicated serialized data and centralizing authoring. Custom fields and custom inspectors provide extendable data structures. The asset and its .meta can be version-controlled.

Shared data needs deliberate ownership: mutation at runtime can affect all objects referencing the asset. Large sets of loaded assets consume memory, and complex relationships need suitable design. ScriptableObject assets are not a general-purpose persistence mechanism for player saves in a built application.

## ScriptableObject versus Prefab

![Comparison of ScriptableObject and prefab concepts](https://github.com/user-attachments/assets/b40c4856-6a7c-45ed-b9c9-33f3183ea0ad)

A Prefab stores a GameObject hierarchy and its components, allowing reusable character, enemy or environment instances. A ScriptableObject stores data independently of an instantiated hierarchy.

For example, define Item asset entries and character base-stat assets, then assign those references to player or enemy prefabs. At runtime each prefab instance stores its own health or inventory state; it should not write per-character values into the shared definitions.

## Create the asset

Create a C# script inheriting ScriptableObject and add CreateAssetMenu so that the Unity Assets > Create menu can create instances.

```csharp
using UnityEngine;

[CreateAssetMenu(fileName = "New Item", menuName = "ScriptableObjects/Item")]
public class Item : ScriptableObject
{
    public string itemName;
    public Sprite itemIcon;
    public int itemValue;
}
```

![ScriptableObject source example](https://github.com/user-attachments/assets/1a4496ea-47d5-4a86-914e-7e44dac8d17c)

Right-click in the Project window and select Create > ScriptableObjects > Item.

![Create a ScriptableObject asset in the Project window](https://github.com/user-attachments/assets/7a243338-3bf2-41df-91ef-ee498c7e88ec)

![New ScriptableObject asset shown in the Editor](https://github.com/user-attachments/assets/24e94f20-f1ed-4ba3-9a3d-0b0d0e5dae04)

Edit the asset fields in the Inspector. Use [SerializeField] for private serializable fields. For complex authoring a CustomEditor can validate values and improve the workflow.

## Reference the asset in components

```csharp
using UnityEngine;

public class Player : MonoBehaviour
{
    public Item equippedItem;

    void Start()
    {
        if (equippedItem != null)
            Debug.Log("Equipped item name: " + equippedItem.itemName);
    }
}
```

Attach Player to a GameObject and assign Item in the Inspector. Create two Player objects that refer to the same item asset to see that both get the shared data. When unique runtime state is needed, make an independent object or copy the relevant fields instead of mutating the shared asset.
