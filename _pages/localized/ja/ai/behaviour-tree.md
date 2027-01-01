---
layout: single
lang: ja
locale: ja-JP
title: "ゲームAIのBehavior Tree：Selector・SequenceとUnity C#実装"
excerpt: "Behavior Treeのノード、TickとSuccess/Failure/Runningの意味、Unityの移動・待機例を実装します。"
description: "Behavior Treeのノード、TickとSuccess/Failure/Runningの意味、Unityの移動・待機例を実装します。"
permalink: /ja/ai/behaviour-tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-06-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Behavior Treeとは？

Behavior Tree（BT）はAIの行動を階層的に整理する木構造です。データから学習するモデルとは異なり、設計者が定義したルールを実行します。Unityでは自作するか、Visual ScriptingやBehavior Tree用ツールを利用できます。

![Rootと子ノードを持つBehavior Tree](https://github.com/user-attachments/assets/5a37c4d3-33a2-4422-b77d-7aa97137bf12)

## 構成要素

- Root：入口。通常は子を一つ持つ。
- Composite：複数子を管理。Selectorは最初のSuccessまたはRunningを返し、全てFailureならFailure。Sequenceは全子のSuccessが必要で、途中のFailure・Runningで返る。
- Decorator：一つの子を包み、条件・反転・再試行などで動作や結果を変更。
- Leaf：移動、距離確認、待機など具体的な行動・条件。

各TickではSuccess、Failure、Runningを返します。Runningは失敗ではなく複数フレーム続く動作を表せます。Reactive compositeはTickごとに前の子から評価し直し、Memory compositeは以前Runningだった子を再開します。方式を明確にして繰り返し可能な処理を設計しないと副作用が重複する可能性があります。

## 長所と短所

木構造は可読性、再利用性、拡張性が高く優先順位を表現しやすいですが、実装に手間がかかり大きな木を毎フレーム評価すると負荷が増えます。選択された分岐のログや可視化がデバッグに役立ちます。

## Unity C#の基本構造と移動Leaf

以下のクラスをBehaviorNodes.csなどに保存します。条件と移動ノードを分離し、対象が存在しない時にFailureを返します。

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

このCompositeはReactive式です。複雑な木ではRunning中の処理中断や共有木定義とエージェントごとの状態の分離も考慮してください。

## Behavior Treeの組み立て

AIController.csを保存してGameObjectに追加し、別オブジェクトのTransformをtargetに設定します。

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

旧例は範囲内条件を先にチェックしてから移動していたため、範囲外の対象へ近づけませんでした。この例では近ければ待機、遠くに対象があれば接近、対象なしなら待機を選び、毎フレーム評価します。小規模例では直接座標を変えますが、物理オブジェクトやNavMeshAgentなら対応する移動方式を使い競合を防ぎます。

## 動作確認

stopRadiusの外から始めると対象へ近づき、範囲内で停止します。範囲内で開始するとその場で待機します。対象を削除するとNull参照なしで待機を選びます。対象を動的に差し替える汎用システムではLeafに初期Transformを固定せず、BlackboardやProviderで現在対象を参照する設計にします。

## 参考資料

- [Unity navigation documentation](https://docs.unity3d.com/Manual/nav-NavigationSystem.html)
