---
layout: single
lang: ja
locale: ja-JP
title: "Unity NavMeshの使い方：Agent・Obstacle・Bake・Off-Mesh Link"
excerpt: "歩行可能領域を生成し、Agentで目的地へ移動し、Off-Mesh Linkを独自に一回ずつ処理します。"
description: "歩行可能領域を生成し、Agentで目的地へ移動し、Off-Mesh Linkを独自に一回ずつ処理します。"
permalink: /ja/unity/navmesh/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-04-15
last_modified_at: 2027-01-01
---

## NavMeshとは

NavMeshはシーン内の歩行可能面を表すナビゲーションメッシュです。Agentは生成済み形状、通行可能Area、自身の寸法に基づいて障害物を回避し経路を探索します。ゲーム世界用の経路検索アプリのような仕組みです。

| 要素 | 役割 |
|---|---|
| NavMesh | 経路候補となる歩行可能な形状 |
| NavMeshAgent | 経路追従、移動、局所回避 |
| OffMeshLink / NavMeshLink | 段差や隙間など離れた領域の接続 |
| NavMeshObstacle | 障害領域の定義。Carvingで経路領域を加工可能 |

[元サンプルリポジトリ](https://github.com/ChoiYoungChan/Unity_navmesh_sample)

## ナビゲーションメッシュを生成する

画像は旧Navigationウィンドウの例です。AI Navigationパッケージを使う版では対応するNavMeshSurface、Link、Bake機能を利用します。

### 1. Navigationウィンドウ

Window > AI > Navigationを開きます。

![旧Navigationウィンドウを開く](/assets/images/post/Unity/Unity/navmesh_001.png)
![旧Navigationタブ](/assets/images/post/Unity/Unity/navmesh_000.png)

### 2. 通行可能な形状を設定

旧Objectタブで対象形状をNavigation Staticにし、地面をWalkable、通行不可領域をNot Walkableに設定します。

![ObjectのNavigation設定](/assets/images/post/Unity/Unity/navmesh_003.png)
![歩行可能・不可領域の設定](/assets/images/post/Unity/Unity/navmesh_004.png)

### 3. AgentとBakeパラメータ

![Agent設定](/assets/images/post/Unity/Unity/navmesh_006.png)
![Bakeパラメータ](/assets/images/post/Unity/Unity/navmesh_005.png)

Radiusは周囲の必要空間、Heightは垂直方向の必要空間、Step Heightは乗り越えられる段差の高さ、Max Slopeは移動可能な坂の最大傾斜です。Bake時の寸法は生成メッシュに影響し、実行時AgentのRadiusだけ変更してもメッシュは再生成されません。[Unity 2021.3高度な設定](https://docs.unity3d.com/kr/2021.3/Manual/nav-AdvancedSettings.html)も参照してください。

### 4. Bakeとコンポーネントの設定

形状とAgentパラメータを指定してBakeします。Sceneビュー上の青い領域が歩行可能なNavMeshです。

![NavMeshAgentコンポーネントの設定](/assets/images/post/Unity/Unity/navmesh_008.png)
![NavMeshObstacleコンポーネント](/assets/images/post/Unity/Unity/navmesh_007.png)

移動するキャラクターにはNavMeshAgent、移動を妨げる物体にはNavMeshObstacleを追加します。

* Agent Typeは互換性のあるBake済みメッシュを選択。Base OffsetはTransformとAgent円柱の垂直関係を調整。
* Speed、Angular Speed、Acceleration、Stopping Distanceは移動を制御。Auto Brakingは目的地付近で減速し、連続巡回時は用途に応じて無効化。
* Radius、Height、Quality、Priorityは回避処理を制御。空間、回避の精度、CPU負荷のバランスで選ぶ。Priorityは0〜99で0が最高。
* Auto Traverse OffMeshLinkは自動リンク移動。独自アニメーションなら無効化。Auto Repathは経路無効化後の再探索に関係する。Area Maskは通行可能Areaを選ぶ。

## 目的地へ移動するコード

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

Agentを生成済みNavMesh上に配置し、目的地を設定します。毎フレーム経路を要求せず、目的地が一定以上（例では0.2ユニット）移動したとき再計算します。SetDestinationが成功しても完全な経路が得られるとは限らないため、pathPending、pathStatus、remainingDistanceで到達可能性を確認します。

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/navmesh_16.mp4" type="video/mp4"></video>

## Off-Mesh Linkで離れた領域を接続

旧Navigationウィンドウでは選択オブジェクトのリンク生成を有効にし、JumpのAreaと高さ・距離を設定してBakeします。

![旧オブジェクトリンク設定](/assets/images/post/Unity/Unity/navmesh_013.png)
![Bakeのジャンプ距離・高さ](/assets/images/post/Unity/Unity/navmesh_014.png)
![Bake済みリンクの可視化](/assets/images/post/Unity/Unity/navmesh_015.png)

明示的な接続には旧OffMeshLink、またはAI Navigationの対応するNavMeshLinkを追加します。開始・終了地点と許可方向を設定し、各地点を歩行可能領域内または十分近くに置きます。

![OffMeshLinkコンポーネントの追加](/assets/images/post/Unity/Unity/navmesh_009.png)
![リンクのInspector](/assets/images/post/Unity/Unity/navmesh_010.png)
![開始・終了Transformの設定](/assets/images/post/Unity/Unity/navmesh_011.png)
![リンク設定の例](/assets/images/post/Unity/Unity/navmesh_012.png)
![Agentと目的地の設定](/assets/images/post/Unity/Unity/navmesh_18.png)

自動移動ならautoTraverseOffMeshLinkを有効にします。手動アニメーションでは無効にし、移動中のCoroutineは一つだけにします。リンク通過中の毎フレームでStartCoroutineを実行すると、複数処理が競合します。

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

この例は一つのリンクを線形補間で移動し、完了を明示します。完全なジャンプ演出の実装ではありません。必要に応じて高さのカーブ、Animator同期、キャンセル処理を追加します。

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/navmesh_17.mp4" type="video/mp4"></video>

## 動作確認

到達可能、障害物の向こう側、移動する目的地、許可方向ごとのリンクを試します。動かない場合はAgent Type、isOnNavMesh、Area Mask、目的地、経路状態を確認します。大量のAgentで高品質回避を使用する前に、代表的なシーンで負荷を測定しましょう。
