---
layout: single
lang: ja
locale: ja-JP
title: "UnityのCollisionとColliderの違い：物理衝突・Trigger・イベント"
excerpt: "Colliderの形状を選び、Rigidbodyとの関係と衝突・Triggerイベントの扱いを理解します。"
description: "Colliderの形状を選び、Rigidbodyとの関係と衝突・Triggerイベントの扱いを理解します。"
permalink: /ja/unity/collision-collider/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-06-20
last_modified_at: 2027-01-01
---

## CollisionとCollider

Collisionはプレイヤーが壁に当たるなど、オブジェクト間で発生する物理的な相互作用です。Colliderコンポーネントは衝突判定に使う見えない形状を定義します。見た目のメッシュだけでは物理的な接触は発生しません。Unityの物理エンジンは設定に応じて接触、運動、イベントの呼び出しを処理します。

### 形状の選び方

| 3D Collider | 使用例 |
|---|---|
| Box Collider | 箱、壁、直方体 |
| Sphere Collider | 球、ボール |
| Capsule Collider | キャラクター、円筒に近い形状 |
| Mesh Collider | 詳細な静的形状、対応する凸形状の動的オブジェクト |

2DゲームではCircleCollider2D、BoxCollider2D、PolygonCollider2D、EdgeCollider2Dを使用します。2D・3D物理は別のシステムなので、Collider2DにはRigidbody2Dと2Dイベントを合わせます。

単純形状は演算負荷が低く、多くの場面で十分です。Mesh Colliderは詳細な形状に適していますが、CPU負荷や動的Rigidbodyの制限がある点に注意します。

### RigidbodyとIs Trigger

Rigidbodyは質量、重力、速度、Kinematicなどの物理特性を持たせます。RigidbodyのないColliderは通常静的な壁のように動作し、移動する物体を止めることができます。ただし静的Collider同士では動的な物体と同じイベントは発生しません。通常の3D衝突イベントでは、少なくとも片方に適切な非KinematicのRigidbodyが必要です。Triggerイベントでも一般的な構成では少なくとも片方にRigidbodyが必要です。

Is Triggerを有効にすると重なりを検知する一方、物理的に押し返しません。アイテム取得やドアへの進入の検出に便利です。

### コールバック

| Collision | Trigger | 動作 |
|---|---|---|
| OnCollisionEnter | OnTriggerEnter | 接触・重なり開始 |
| OnCollisionStay | OnTriggerStay | 物理シミュレーション中の継続 |
| OnCollisionExit | OnTriggerExit | 接触・重なり終了 |

Stayは物理ステップに関連し、描画フレームごとに必ず実行されるわけではありません。繰り返し呼ばれる処理では高負荷な操作を避けます。

## Layer Collision Matrix

Edit > Project Settings > PhysicsまたはPhysics 2Dでレイヤー間の衝突を制御できます。例えばPlayerとEnemy、環境レイヤーの必要な組み合わせだけを許可すると無駄な物理演算を削減できます。

## コード例

```csharp
using UnityEngine;

public class CollisionHandler : MonoBehaviour
{
    void OnCollisionEnter(Collision collision)
    {
        Debug.Log(gameObject.name + " collided with " + collision.gameObject.name);
        if (collision.gameObject.CompareTag("Player"))
            Debug.Log("Player collided!");
    }

    void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Player"))
            Debug.Log("Player entered the trigger!");
    }
}
```

ColliderのあるGameObjectに追加し、対象オブジェクトのRigidbody、タグ、レイヤーを設定します。Is Triggerを無効・有効にして結果を比較します。2Dでは引数にCollision2D、Collider2Dを使用し、OnCollisionEnter2D、OnTriggerEnter2Dに変更します。

## 長所・短所と確認

物理衝突は摩擦や反発などを表現できますが、複雑な接触は負荷が高く予測しにくい場合があります。Triggerは物理反応なしで領域イベントを実装できます。形状の選択は負荷、正確性、設定工数のバランスです。イベントが発生しない場合はBody構成、Layer Matrix、Colliderの有効状態、2D/3Dの整合を確認します。
