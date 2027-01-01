---
layout: single
lang: en
locale: en-US
title: "Behavior trees for game AI: selectors, sequences and Unity C# implementation"
excerpt: "Understand behavior-tree node types and tick semantics and implement a working Unity movement/idle controller."
description: "Understand behavior-tree node types and tick semantics and implement a working Unity movement/idle controller."
permalink: /en/ai/behaviour-tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-06-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is a behavior tree?

A behavior tree (BT) is a hierarchical structure for organizing AI behavior. Unlike a model trained from data, a BT implements explicitly designed rules. Unity developers can implement trees themselves or use visual scripting and established behavior-tree packages.

![Behavior tree with root and child branches](https://github.com/user-attachments/assets/5a37c4d3-33a2-4422-b77d-7aa97137bf12)

## Components

- Root: entry point, typically one child.
- Composite: coordinates multiple children. Selector returns the first success or running child; if all fail it fails. Sequence requires all children to succeed and pauses on failure/running.
- Decorator: wraps one child and alters its execution or outcome (condition, inverter, retry).
- Leaf: an action or condition such as move, check distance or wait.

Each evaluation tick returns Success, Failure or Running. Running is not failure: the action may span multiple frames. A reactive composite reevaluates earlier children each tick, whereas a memory composite resumes the previously running child. Choose explicitly; repeated side effects can occur with reactive trees if actions are not designed to be repeatable.

## Advantages and tradeoffs

Trees are readable, reusable and extensible and can express priority-based behavior. They take implementation effort, can be expensive if a huge tree runs every frame, and need tracing to diagnose why a branch was selected.

## Unity C# structure and movement leaf

Save node classes in a C# script (e.g. BehaviorNodes.cs). This version uses an explicit condition and movement leaf and returns failure when target is missing.

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

public abstract class Node {
    public enum State { Success, Failure, Running }
    public abstract State Tick();
}

public sealed class Selector : Node {
    readonly IReadOnlyList<Node> children;
    public Selector(params Node[] nodes) => children = nodes;
    public override State Tick() {
        foreach (var child in children) {
            var result = child.Tick();
            if (result != State.Failure) return result;
        }
        return State.Failure;
    }
}

public sealed class Sequence : Node {
    readonly IReadOnlyList<Node> children;
    public Sequence(params Node[] nodes) => children = nodes;
    public override State Tick() {
        foreach (var child in children) {
            var result = child.Tick();
            if (result != State.Success) return result;
        }
        return State.Success;
    }
}

public sealed class Condition : Node {
    readonly Func<bool> predicate;
    public Condition(Func<bool> predicate) => this.predicate = predicate;
    public override State Tick() => predicate() ? State.Success : State.Failure;
}

public sealed class MoveToTarget : Node {
    readonly Transform actor, target;
    readonly float speed, stopRadius;
    public MoveToTarget(Transform actor, Transform target, float speed, float stopRadius) {
        this.actor = actor; this.target = target;
        this.speed = speed; this.stopRadius = stopRadius;
    }
    public override State Tick() {
        if (actor == null || target == null) return State.Failure;
        if (Vector3.Distance(actor.position, target.position) <= stopRadius)
            return State.Success;
        actor.position = Vector3.MoveTowards(actor.position, target.position,
                                             speed * Time.deltaTime);
        return State.Running;
    }
}

public sealed class Idle : Node {
    public override State Tick() => State.Running;
}
```

These are reactive composites. For very complex trees, consider running-node cancellation and storing each agent's private state outside shared tree definitions.

## Compose the tree

Save AIController.cs and attach it to a GameObject. Assign another Transform as its target.

```csharp
using UnityEngine;

public class AIController : MonoBehaviour {
    public Transform target;
    public float speed = 2f;
    public float stopRadius = 1.5f;
    Node rootNode;
    void Start() {
        var near = new Condition(() => target != null &&
            Vector3.Distance(transform.position, target.position) <= stopRadius);
        var hasTarget = new Condition(() => target != null);
        rootNode = new Selector(
            new Sequence(near, new Idle()),
            new Sequence(hasTarget, new MoveToTarget(transform, target, speed, stopRadius)),
            new Idle());
    }
    void Update() => rootNode?.Tick();
}
```

The original composition checked that the target was already within range before running a move-to-target action; it could not approach an out-of-range target. Here the selector first chooses idle when already near, then approaches any available distant target, otherwise idles. It evaluates every frame. Direct position changes suit this small example; a physics object or NavMeshAgent requires its respective movement mechanism to avoid conflicts.

## Verify behavior

Start outside stopRadius: actor moves toward target until the radius is reached. Start within stopRadius: actor stays idle. Remove target: tree selects idle without null dereference. For reusable dynamic-target systems, store the current target in a shared blackboard or access it through a provider rather than fixing the initial Transform in a leaf.

## Further reading

- [Unity navigation documentation](https://docs.unity3d.com/Manual/nav-NavigationSystem.html)
