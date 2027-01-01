---
layout: single
lang: ja
locale: ja-JP
title: "Unity UniTask：async/await、Webリクエスト、キャンセル"
excerpt: "コルーチンとUniTaskを比較し、結果のawait、例外処理、Unityオブジェクト破棄時のキャンセルを学びます。"
description: "コルーチンとUniTaskを比較し、結果のawait、例外処理、Unityオブジェクト破棄時のキャンセルを学びます。"
permalink: /ja/unity-code/unitask/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-03-08
last_modified_at: 2027-01-01
---

## UniTaskとは
UniTaskはUnityのPlayer Loopを対象としたC# async/awaitライブラリです。軽量なawaitable型を提供し、フレーム待機、非同期アセット読み込み、UnityWebRequestなどと連携できます。戻り値、例外、キャンセルトークンを扱い、複数段階の非同期処理を順次処理のように記述できます。

## 特徴とコルーチンとの比較
Unityのコルーチンは通常、コンパイラ生成のIEnumerator状態オブジェクトやyield命令を使います。管理オブジェクトの割り当てやフレームをまたぐ状態保持が発生します。UniTaskは構造体ベースのawaitable、独自のasyncメソッドビルダー、対応箇所でのプーリングによって割当を減らします。ただしstructは必ずスタックに置かれるわけではなく、すべてのUniTaskが割当ゼロではありません。クロージャー、例外、継続処理、依存ライブラリも割り当てを行う場合があります。開発ビルドのProfilerでGC AllocやCPU時間を比較しましょう。

簡単な低頻度の待機やシーン演出はコルーチンで十分です。高頻度・複雑な非同期フローの合成やキャンセルにはUniTaskが有効な場合があります。通常は双方ともUnity Player Loopで再開され、awaitは自動的にバックグラウンド実行する仕組みではありません。

## 導入と待機
[UniTask](https://github.com/Cysharp/UniTask)の対応Unity版と導入手順に従って追加し、using Cysharp.Threading.Tasksを記述します。待機できるメソッドはasync UniTaskまたはUniTask<T>とします。Forget()は意図的に結果を待たないエントリーポイントのためのもので、あらゆるUniTaskの開始に必須ではありません。呼び出し側が結果を利用する場合はawaitします。

~~~csharp
using System;
using System.Collections;
using System.Threading;
using Cysharp.Threading.Tasks;
using UnityEngine;

// Inside a MonoBehaviour:
IEnumerator MyCoroutine()
{
    yield return new WaitForSeconds(1f);
    Debug.Log("Coroutine: one second");
}

async UniTask MyAsyncMethod(CancellationToken token)
{
    await UniTask.Delay(TimeSpan.FromSeconds(1), cancellationToken: token);
    Debug.Log("UniTask: one second");
}

void Start()
{
    StartCoroutine(MyCoroutine());
    MyAsyncMethod(this.GetCancellationTokenOnDestroy()).Forget();
}
~~~

既定では双方ともスケールされた時間で待機します。ポーズ中のUIなどの場合は適切なunscaled time設定を選びます。破棄トークンで処理をオブジェクトの寿命に合わせます。

## Webリクエストと戻り値
非推奨のWWWよりUnityWebRequestを利用します。非同期処理が失敗時にUnityWebRequestExceptionを送出することがあるため、await後のステータス確認だけですべての失敗を処理できません。

~~~csharp
using System.Threading;
using Cysharp.Threading.Tasks;
using UnityEngine.Networking;

async UniTask<string> DownloadText(CancellationToken token)
{
    using (UnityWebRequest request =
           UnityWebRequest.Get("https://www.example.com"))
    {
        await request.SendWebRequest().ToUniTask(cancellationToken: token);
        return request.downloadHandler.text;
    }
}
~~~

呼び出し側のasyncメソッドでawait DownloadText(token)を使い、キャンセルと通信エラー（UnityWebRequestExceptionなど）を区別して処理・再試行・エラー表示を行います。usingでリクエストを解放します。機密レスポンスのログや不要な大容量テキストの保持を避けます。

## キャンセル
CancellationTokenは協調的な中止信号であり、あらゆる処理を強制中断するものではありません。対応する待機・アセット・通信APIに渡し、キャンセル後は結果の利用を中止します。不要になったCancellationTokenSourceはDisposeします。

~~~csharp
using System;
using System.Threading;
using Cysharp.Threading.Tasks;
using UnityEngine;

public class CancellableExample : MonoBehaviour
{
    CancellationTokenSource cts;

    void Start()
    {
        cts = CancellationTokenSource.CreateLinkedTokenSource(
            this.GetCancellationTokenOnDestroy());
        RunAsync(cts.Token).Forget();
    }
    async UniTask RunAsync(CancellationToken token)
    {
        try
        {
            await UniTask.Delay(TimeSpan.FromSeconds(5),
                                cancellationToken: token);
            Debug.Log("Task completed");
        }
        catch (OperationCanceledException) when (token.IsCancellationRequested)
        {
            Debug.Log("Task cancelled");
        }
    }
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Space)) cts?.Cancel();
    }
    void OnDestroy()
    {
        cts?.Cancel();
        cts?.Dispose();
    }
}
~~~

5秒以内にSpaceを押すか、オブジェクトを破棄するとキャンセルされます。リンクしたSourceは破棄トークンの通知も受けます。破棄ではなく無効化で中止したい（プーリングなど）場合は、enable/disableに合わせて別のSourceを作成・中止し、再有効化時に作り直します。

## 実践のポイント
- 結果と例外を受け取るにはawait、意図したfire-and-forget境界でのみForget。
- Unity APIは明示的に別コンテキストへ対応するものを除きメインスレッドで扱う。
- メインスレッドの.ResultやWait()は停止やデッドロックにつながるため避ける。
- 実際のアロケーションとフレーム時間をコルーチンと比較し、割当ゼロという宣伝だけで置換しない。

基本モデルは[Unityコルーチン](/unity%20code/coroutine/)も参照してください。
