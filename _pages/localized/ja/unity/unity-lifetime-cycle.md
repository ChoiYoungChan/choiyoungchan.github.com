---
layout: single
lang: ja
locale: ja-JP
title: "Unity MonoBehaviourのライフサイクル：実行順序と設計の基本"
excerpt: "Awake・Start・Update・FixedUpdate・LateUpdateと終了処理の使い分けを理解します。"
description: "Awake・Start・Update・FixedUpdate・LateUpdateと終了処理の使い分けを理解します。"
permalink: /ja/unity/unity-lifetime-cycle/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-06-20
last_modified_at: 2027-01-01
---

## ライフサイクルとは

UnityはMonoBehaviourを継承するコンポーネントに対して、GameObjectの生存期間の各段階で決められたメソッドを呼び出します。自分でメインループから呼ぶのではなくエンジンにより実行されます。

| 関数 | 実行時期 | 使用例 |
|---|---|---|
| Awake | 有効なオブジェクトの初期化時に一度。初期状態で非アクティブの場合は有効化まで遅れることがある | 参照キャッシュ、初期状態の確立 |
| OnEnable | コンポーネントが有効かつアクティブになったとき | イベント購読 |
| Start | 有効スクリプトの最初のフレーム更新前に一度 | Awake後の実行時初期化 |
| FixedUpdate | 物理時間ステップごと。1描画フレームに0回、1回、複数回の場合がある | Rigidbodyへの力、物理移動 |
| Update | 有効時、描画フレームごと | 入力、非物理ゲームロジック |
| LateUpdate | フレームのUpdate後 | 追従カメラ、依存する表示処理 |
| OnDisable | 無効化・非アクティブ化時 | 購読解除、処理停止 |
| OnDestroy | 通常の破棄でアクティブ経験のあるオブジェクトの生存期間が終了 | 残ったリソースの解放 |

OnTriggerEnter/Stay/Exit、OnCollisionEnter/Stay/Exitは物理シミュレーションのイベントです。決まった描画フレーム間隔ではなく、物理ステップ・Body構成に依存します。

## 一般的な実行順

```text
Initialization: Awake -> OnEnable -> Start
Frame: 0 or more FixedUpdate / physics steps -> Update -> LateUpdate
Deactivation: OnDisable
Reactivation: OnEnable (Start does not normally repeat)
Destruction: OnDisable if needed -> OnDestroy
```

一つのコンポーネントの流れを簡略化した図です。異なるGameObject間のAwakeの順序が常に同じとは限りません。シーンロードと実行時Instantiateにも違いがあります。任意の順序に依存するより、明示的な初期化や依存関係注入が有効です。

## コード例

```csharp
using UnityEngine;

public class LifecycleExample : MonoBehaviour
{
    Rigidbody body;
    Vector3 direction;

    void Awake() => body = GetComponent<Rigidbody>();
    void OnEnable() => Debug.Log("Enabled");
    void Start() => Debug.Log("Ready");
    void Update() => direction = new Vector3(Input.GetAxisRaw("Horizontal"), 0, 0);
    void FixedUpdate() => body.AddForce(direction * 5f);
    void LateUpdate() { /* follow-up visual updates */ }
    void OnDisable() => Debug.Log("Disabled");
    void OnDestroy() => Debug.Log("Destroyed");
}
```

同じオブジェクトにRigidbodyがあり、旧Input ManagerのAxis設定がある例です。Updateで入力を取得し、FixedUpdateで保持した値を物理計算に適用します。新Input Systemでは設定されたInput Actionsを使用します。GetComponentは毎フレームではなく初期化時にキャッシュし、イベントはOnEnableとOnDisableで対称的に購読・解除します。

## 動作確認

各関数にログを追加してPlayモードを実行し、無効化・再有効化・破棄時の順序を比較します。固定時間ステップとフレームレート制限を変え、物理と描画の周期が独立していることを確認します。

[Unity実行順序ドキュメント（2019.4）](https://docs.unity3d.com/ja/2019.4/Manual/ExecutionOrder.html) · [韓国語版](https://docs.unity3d.com/kr/2019.4/Manual/ExecutionOrder.html)

![Unityライフサイクルの実行順序図](https://github.com/user-attachments/assets/6980bf03-7ba5-4e70-b27b-e29468ffe4cf)
