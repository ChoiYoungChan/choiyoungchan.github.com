---
layout: single
lang: en
locale: en-US
title: "Instantiate and reposition GameObjects at random coordinates in Unity"
excerpt: "Use a BoxCollider-defined sampling area, two UI buttons and a managed list of spawned objects."
description: "Use a BoxCollider-defined sampling area, two UI buttons and a managed list of spawned objects."
permalink: /en/unity-code/unity-random-pos/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-04-16
last_modified_at: 2027-01-01
---

## Define the spawn region

Random placement is useful for decoration, gameplay markers and procedural scenes. The usual steps are specify the region, sample a coordinate, instantiate a prefab at that location, or reposition an existing object.

Use a BoxCollider to represent a region, a prefab reference, a randomization button, a reset button, and a count. Keep a list of placed GameObjects rather than maintaining a separate flag that could become inconsistent.

## Sample local coordinates correctly

A BoxCollider's size and center are expressed in its local space. Sample each local axis between its bounds, then use TransformPoint to convert to world space. This respects translation, rotation and scale. The following example samples along the top face of the box, avoiding an arbitrary hardcoded world y coordinate.

```csharp
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class RandomPlacement : MonoBehaviour
{
    [SerializeField] GameObject prefab;
    [SerializeField] BoxCollider area;
    [SerializeField] Button randomButton, resetButton;
    [SerializeField] int count = 10;
    readonly List<GameObject> objects = new List<GameObject>();

    void OnEnable()
    {
        randomButton.onClick.AddListener(Place);
        resetButton.onClick.AddListener(ResetObjects);
    }
    void OnDisable()
    {
        randomButton.onClick.RemoveListener(Place);
        resetButton.onClick.RemoveListener(ResetObjects);
    }
    Vector3 RandomPosition()
    {
        Vector3 half = area.size * 0.5f;
        Vector3 local = area.center +
            new Vector3(Random.Range(-half.x, half.x), half.y,
                        Random.Range(-half.z, half.z));
        return area.transform.TransformPoint(local);
    }
    void Place()
    {
        if (objects.Count == 0)
        {
            for (int i = 0; i < count; i++)
                objects.Add(Instantiate(prefab, RandomPosition(),
                                        Quaternion.identity));
        }
        else
        {
            foreach (GameObject item in objects)
                if (item != null) item.transform.position = RandomPosition();
        }
    }
    void ResetObjects()
    {
        foreach (GameObject item in objects)
            if (item != null) Destroy(item);
        objects.Clear();
    }
}
```

Attach the component and assign the area, prefab and buttons. On the first click the objects are created, and later clicks only reposition them. Reset destroys the objects and clears the list. If you change count during runtime, reset or implement explicit resizing before the next placement.

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/random_pos_005.mp4" type="video/mp4"></video>

Reset button demonstration:

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/random_pos_006.mp4" type="video/mp4"></video>

## Validate placement

This samples the pivot position, not the entire object's footprint. If its geometry must fit inside the box or avoid overlap, account for its bounds, collision checks and finite retry count. For reproducible tests, use a dedicated seeded random source or controlled test values rather than depending on global Random state shared with other gameplay. Try an area translated, rotated and scaled away from the origin to confirm correctness.
