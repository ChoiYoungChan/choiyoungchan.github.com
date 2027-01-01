---
layout: single
lang: ja
locale: ja-JP
title: "Unity MonoBehaviour：コンポーネント、ライフサイクル、移動実装"
excerpt: "Unityのライフサイクル、Inspector、コンポーネントキャッシュ、フレームレートに依存しない移動を解説します。"
description: "Unityのライフサイクル、Inspector、コンポーネントキャッシュ、フレームレートに依存しない移動を解説します。"
permalink: /ja/unity-code/monobehavior/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-04-15
last_modified_at: 2027-01-01
---

## MonoBehaviourの役割
MonoBehaviourはUnityのGameObjectに取り付けるユーザースクリプトの一般的な基底クラスです。コンポーネント機構とライフサイクルメッセージを通じてTransform、入力、衝突などを扱えます。通常のC#クラス、ScriptableObject、データ指向システムもロジックを実装でき、すべてのクラスをMonoBehaviourにする必要はありません。

## 主な特徴
- コンポーネントベース：Collider、Rigidbody、音声などと組み合わせます。巨大な継承クラスに機能を詰め込みません。
- Inspector連携：対応するpublicフィールドまたはシリアライズしたprivateフィールドを再コンパイルなしに調整できます。
- 継承：独自の動作クラスを作り、Unity固有のコールバックを利用できます。

## ライフサイクルメッセージ
| コールバック | 主な用途 |
| --- | --- |
| Awake | インスタンスのロード時に参照や状態を初期化 |
| OnEnable | 有効かつアクティブになるたび実行 |
| Start | 有効状態で最初のフレーム更新前に一度 |
| Update | 描画フレームごとに実行。入力・通常ロジック |
| FixedUpdate | 固定ステップ（1フレーム0回または複数回）、物理 |
| LateUpdate | 通常のフレーム更新後、カメラ追従など |
| OnDisable | 無効化・非アクティブごとに実行、購読解除 |
| OnDestroy | 過去にアクティブだったオブジェクトの破棄前処理 |

これらはUnityが認識するメッセージ用メソッドで、すべてをoverrideと宣言するわけではありません。別コンポーネント間の実行順を暗黙に仮定しないようにします。Start前に必要な参照はAwakeで初期化すると扱いやすくなります。

## 作成と取り付け
ProjectビューでC# Scriptを作成してPlayerControllerと命名し、ファイル名とクラス名を一致させます。MonoBehaviourを継承し、HierarchyのGameObjectに追加します。以下は従来の入力軸を設定した直接Transform移動の例です。

~~~csharp
using UnityEngine;

public class PlayerController : MonoBehaviour
{
    [SerializeField, Header("Movement"), Tooltip("Units per second")]
    private float speed = 10f;

    void Update()
    {
        float h = Input.GetAxis("Horizontal");
        float v = Input.GetAxis("Vertical");
        Vector3 move = Vector3.ClampMagnitude(new Vector3(h, 0, v), 1f);
        transform.Translate(move * speed * Time.deltaTime, Space.World);
    }
}
~~~

Time.deltaTimeにより毎秒速度を毎フレームの変位に換算します。移動ベクトルをClampMagnitudeすることで二方向最大入力による斜め加速を防ぎます。物理ベースの移動ではUpdateで入力を取得し、FixedUpdateで適切なRigidbody操作を行います。新しいInput SystemではInput.GetAxisの代わりにInput Actionを設定します。

## 活用のポイント
- 安定したコンポーネント参照はAwakeやStartで取得してキャッシュします。
- SerializeFieldでprivateデータを公開し、Headerで整理、Tooltipで説明を追加します。
- Updateの処理を絞ります。物理以外の重い処理をFixedUpdateへ移せば自動的に低コストになるわけではありません。高頻度の割当を減らしProfilerで測定します。
- 不要なUnityオブジェクトはDestroyし、所有するAddressablesハンドルや購読なども個別に解放します。インスタンス破棄はすべての管理メモリの解放ではありません。
- コルーチンで待機やフレーム分割はできますが、意図的に外部実行しない限りCPU負荷はメインスレッドで発生します。

## 動作確認
テストGameObjectへ取り付け、Inspectorで速度調整、移動入力、斜めと直進、異なるフレームレートでの変位を比較します。コンポーネントを無効化・再有効化してライフサイクルの前提も検証します。

[Unity公式MonoBehaviourリファレンス](https://docs.unity3d.com/ScriptReference/MonoBehaviour.html)。
