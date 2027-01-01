---
layout: single
lang: ja
locale: ja-JP
title: "Unity Coroutine：IEnumerator、yield、フレーム単位の処理"
excerpt: "Unityメインスレッド上のコルーチン実行、待機、移動、協調的な処理分割を解説します。"
description: "Unityメインスレッド上のコルーチン実行、待機、移動、協調的な処理分割を解説します。"
permalink: /ja/unity-code/coroutine/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-03-10
last_modified_at: 2027-01-01
---

## コルーチンとは
コルーチンは処理を一時中断し、後で再開できる関数です。通常の同期メソッドは呼び出し後、終了まで実行されます。Unityのコルーチンはエンジンへ制御を返し、後のフレームや条件成立時に再開します。時間待機、複数フレームのアニメーション、チュートリアル、エンジンの非同期処理などに使います。

自動的にバックグラウンドスレッドで動作するわけではありません。yield前やyieldの間のコードはメインスレッドで走るため、重い同期計算・ファイルI/Oはフレームを止め得ます。

## 実行の仕組み
1. StartCoroutineでIEnumeratorのルーチンを開始します。
2. yield returnに到達するか終了するまで実行します。
3. エンジンはyieldの条件に従って後で再開します。
4. 完了か明示的な停止まで反復します。

エンジンは途中のイテレーター状態を保持します。voidではなくIEnumeratorメソッドとして宣言します。

## yield命令
| 指定 | 意味 |
| --- | --- |
| yield return null | 後のフレームで再開 |
| yield return new WaitForSeconds(s) | スケールされた時間で待機 |
| yield return new WaitForSecondsRealtime(s) | スケールなしで待機 |
| yield return new WaitForFixedUpdate() | 固定更新ループに同期 |
| yield return new WaitUntil(predicate) | 条件が真になるまで待機 |
| yield return new WaitWhile(predicate) | 条件が真の間待機 |
| yield return StartCoroutine(other) | 入れ子の完了を待機 |
| yield return operation | 対応するエンジン非同期処理を待機 |

WaitForSecondsは厳密な実時間を保証しません。フレームのスケジューリングとtimeScaleが再開タイミングに影響します。

## 例1：時間遅延
~~~csharp
using System.Collections;
using UnityEngine;

public class DelayExample : MonoBehaviour
{
    void Start()
    {
        StartCoroutine(PrintAfterDelay(3f, "Three seconds elapsed"));
    }
    IEnumerator PrintAfterDelay(float seconds, string message)
    {
        yield return new WaitForSeconds(seconds);
        Debug.Log(message);
    }
}
~~~

指定したscaled timeの経過後のフレームでメッセージを出力します。timeScaleがゼロのポーズメニューで独立したタイマーが必要ならRealtime版を選びます。

## 例2：フレームごとの移動
~~~csharp
using System.Collections;
using UnityEngine;

public class MoveExample : MonoBehaviour
{
    [SerializeField] Transform target;
    [SerializeField, Min(0.01f)] float speed = 1f;

    void Start()
    {
        if (target != null && speed > 0f)
            StartCoroutine(MoveTowardsTarget());
    }
    IEnumerator MoveTowardsTarget()
    {
        while (target != null)
        {
            Vector3 destination = target.position;
            transform.position = Vector3.MoveTowards(
                transform.position, destination, speed * Time.deltaTime);
            if (transform.position == destination) yield break;
            yield return null;
        }
    }
}
~~~

対象のnullと正の速度を確認します。Time.deltaTimeで毎秒速度を換算し、MoveTowardsは目標を超えません。対象が移動し続けると終了しない可能性があるため、ゲーム要件に応じタイムアウトや明示的終了を設けます。この例は直接Transform移動であり、物理移動とは分けて設計します。

## 例3：非同期待機のシミュレーション
~~~csharp
using System.Collections;
using UnityEngine;

public class AsyncSimulation : MonoBehaviour
{
    void Start() { StartCoroutine(SimulateWait()); }

    IEnumerator SimulateWait()
    {
        Debug.Log("Operation started");
        yield return new WaitForSeconds(2f);
        Debug.Log("Operation completed");
    }
}
~~~

これは2秒の待ちを模擬するだけで、実際にバックグラウンドで処理を実行するわけではありません。通信ならyield return request.SendWebRequest()で完了を待ち、結果を確認します。純粋な重いCPU処理は適切なバックグラウンド処理へ移すか、小さく測定済みのバッチに分割してyieldします。

## 長所と限界
複数フレームの流れを読みやすく記述でき、待機全体にわたってフレームをブロックせず、状態を持つ演出やチュートリアルを構築できます。一方、イテレーターオブジェクトや繰り返しのyield命令は割当を行う場合があります。固定の待機を何度も使う場合は、意味が合うときに待機命令のキャッシュを検討し、Profilerで確認します。

入れ子が深いとデバッグ・所有関係・終了処理が複雑になります。StartCoroutineのCoroutineハンドルを保存し、置換時はStopCoroutine(handle)で終了します。開始・終了のオーバーロードを不整合にしないようにします。GameObjectの非アクティブ化で停止しますが、MonoBehaviourのenabledのみをfalseにしても必ずしも停止しません。必要に応じOnDisableで明示的に整理します。停止後に次のyield以降の処理が実行されるとは仮定しません。

複雑な非同期合成・戻り値・キャンセルは[UniTask](/unity%20code/unitask/)も比較してください。[Unity公式コルーチン資料](https://docs.unity3d.com/Manual/Coroutines.html)。
