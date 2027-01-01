---
layout: single
lang: en
locale: en-US
title: "Unity NavMesh tutorial: agents, obstacles, baking and Off-Mesh Links"
excerpt: "Build navigable surfaces, move a character toward a destination, and implement one-at-a-time custom Off-Mesh Link movement."
description: "Build navigable surfaces, move a character toward a destination, and implement one-at-a-time custom Off-Mesh Link movement."
permalink: /en/unity/navmesh/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-04-15
last_modified_at: 2027-01-01
---

## What is a NavMesh?

A navigation mesh represents the walkable surface of a scene. Navigation agents find feasible paths around obstacles according to the baked geometry, allowed areas and their dimensions. Think of it like a route planner, but for movement in a game world.

| Component | Responsibility |
|---|---|
| NavMesh | Walkable geometry used for route calculation |
| NavMeshAgent | Path following, movement and local avoidance |
| OffMeshLink / NavMeshLink | Connect separated regions such as ledges, gaps or special routes |
| NavMeshObstacle | Represent a blocked area; optional carving can modify navigation |

[Original sample repository](https://github.com/ChoiYoungChan/Unity_navmesh_sample)

## Bake a navigation mesh

The screenshots show the older built-in Navigation workflow. In versions where navigation is supplied through the AI Navigation package, use the corresponding NavMeshSurface/Link components and bake controls.

### 1. Navigation window

Open Window > AI > Navigation.

![Open the legacy Navigation window](/assets/images/post/Unity/Unity/navmesh_001.png)
![Legacy Navigation tab](/assets/images/post/Unity/Unity/navmesh_000.png)

### 2. Set walkable geometry

On the older Object tab mark geometry relevant to navigation as Navigation Static. Choose Walkable for terrain and Not Walkable for areas the agent must avoid.

![Configure object navigation properties](/assets/images/post/Unity/Unity/navmesh_003.png)
![Walkable and blocked object settings](/assets/images/post/Unity/Unity/navmesh_004.png)

### 3. Agent and bake parameters

![Agent settings](/assets/images/post/Unity/Unity/navmesh_006.png)
![Bake parameters](/assets/images/post/Unity/Unity/navmesh_005.png)

Radius defines clearance around agents, Height is required vertical clearance, Step Height is the maximum step the agent can climb, and Max Slope limits traversable inclines. These bake-time parameters affect the generated mesh; changing the runtime agent radius alone does not regenerate it. See [Unity 2021.3 advanced settings](https://docs.unity3d.com/kr/2021.3/Manual/nav-AdvancedSettings.html).

### 4. Bake and assign components

Click Bake after configuring object geometry and agent parameters. Blue regions show navigable surfaces in the original Scene view.

![NavMeshAgent component and settings](/assets/images/post/Unity/Unity/navmesh_008.png)
![NavMeshObstacle component](/assets/images/post/Unity/Unity/navmesh_007.png)

Add NavMeshAgent to a character and NavMeshObstacle to objects that block movement.

* Agent Type selects a compatible baked mesh. Base Offset changes the vertical relationship between the transform and agent cylinder.
* Speed, Angular Speed, Acceleration and Stopping Distance control steering. Auto Braking helps the agent slow for the goal; disable it for continuous waypoint traversal when appropriate.
* Radius, Height, Quality and Priority control avoidance. Smaller or lower-quality configurations trade realism for space or CPU budget. Priority is 0–99, with 0 highest.
* Auto Traverse OffMeshLink allows automatic link traversal. Disable it for a custom animation or interpolation. Auto Repath may request a new path after invalidation. Area Mask controls allowed area types.

## Move toward a target

```csharp
using UnityEngine;
using UnityEngine.AI;

[RequireComponent(typeof(NavMeshAgent))]
public class Movement : MonoBehaviour
{
    [SerializeField] Transform target;
    NavMeshAgent agent;
    Vector3 lastTarget;

    void Start()
    {
        agent = GetComponent<NavMeshAgent>();
        SetTarget();
    }

    void Update()
    {
        if (target != null && (target.position - lastTarget).sqrMagnitude > 0.04f)
            SetTarget();
    }

    void SetTarget()
    {
        if (target == null || !agent.isOnNavMesh) return;
        lastTarget = target.position;
        agent.SetDestination(lastTarget);
    }
}
```

Place the agent on a baked surface and assign a valid target. Recalculate only when the target moves a meaningful distance (this example uses 0.2 units), rather than requesting a new destination on every frame. A successful SetDestination request does not guarantee a complete path. Check pathPending, pathStatus and remainingDistance to detect unreachable goals.

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/navmesh_16.mp4" type="video/mp4"></video>

## Connect separated regions with an Off-Mesh Link

In the historical Navigation window, enable link generation for selected objects and configure the Jump area and bake jump height/distance.

![Legacy object link settings](/assets/images/post/Unity/Unity/navmesh_013.png)
![Jump distance and height for baking](/assets/images/post/Unity/Unity/navmesh_014.png)
![Baked link visualization](/assets/images/post/Unity/Unity/navmesh_015.png)

For explicit links, add an OffMeshLink component in the older workflow, or the appropriate NavMeshLink in the AI Navigation package. Specify start/end positions and permitted direction. Put endpoints within or reasonably close to the walkable mesh.

![Add an OffMeshLink component](/assets/images/post/Unity/Unity/navmesh_009.png)
![Link Inspector fields](/assets/images/post/Unity/Unity/navmesh_010.png)
![Set start and end transforms](/assets/images/post/Unity/Unity/navmesh_011.png)
![Example link configuration](/assets/images/post/Unity/Unity/navmesh_012.png)
![Agent and target configuration](/assets/images/post/Unity/Unity/navmesh_18.png)

For automatic traversal, leave autoTraverseOffMeshLink enabled. To animate manually, disable it and ensure only one traversal coroutine is active. Calling StartCoroutine on every frame during a link creates competing routines.

```csharp
using System.Collections;
using UnityEngine;
using UnityEngine.AI;

[RequireComponent(typeof(NavMeshAgent))]
public class NavOffMeshLinkController : MonoBehaviour
{
    [SerializeField] Transform target;
    [SerializeField] float traverseSpeed = 5f;
    NavMeshAgent agent;
    bool traversing;

    void Start()
    {
        agent = GetComponent<NavMeshAgent>();
        agent.autoTraverseOffMeshLink = false;
        if (target != null && agent.isOnNavMesh)
            agent.SetDestination(target.position);
    }

    void Update()
    {
        if (!traversing && agent.isOnOffMeshLink)
            StartCoroutine(Traverse());
    }

    IEnumerator Traverse()
    {
        traversing = true;
        OffMeshLinkData data = agent.currentOffMeshLinkData;
        Vector3 start = transform.position;
        Vector3 end = data.endPos + Vector3.up * agent.baseOffset;
        float duration = Mathf.Max(0.01f, Vector3.Distance(start, end)
                                      / Mathf.Max(0.01f, traverseSpeed));
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            transform.position = Vector3.Lerp(start, end, t / duration);
            yield return null;
        }
        transform.position = end;
        agent.CompleteOffMeshLink();
        traversing = false;
    }
}
```

This interpolates the agent's transform across one link and explicitly marks it complete. It illustrates movement rather than a complete jumping animation; add a vertical curve, animator synchronization or cancellation if needed.

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/navmesh_17.mp4" type="video/mp4"></video>

## Verify behavior

Test a reachable destination, a destination behind a blocked area, a moving target and a link in each allowed direction. If the agent is not moving, verify the Agent Type, isOnNavMesh, area mask, target coordinates and path status. Measure navigation costs with several agents in a representative scene before enabling expensive avoidance on all of them.
