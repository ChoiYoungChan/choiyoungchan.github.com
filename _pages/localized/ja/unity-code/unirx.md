---
layout: single
lang: ja
locale: ja-JP
title: "Unity UniRx：リアクティブストリーム、演算子、スケジューラ、購読解除"
excerpt: "ObservableでUnityイベントを表現し、ストリーム合成、UI更新、購読寿命を管理します。"
description: "ObservableでUnityイベントを表現し、ストリーム合成、UI更新、購読寿命を管理します。"
permalink: /ja/unity-code/unirx/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-02-25
last_modified_at: 2027-01-01
---

## UniRxとは
UniRxはUnity向けのReactive Extensions（Rx）です。個別のコールバックを散在させず、イベントをObservableのストリームとして表現します。処理のパイプラインを通して値を加工し、購読者が結果を受け取ります。

## 主な特徴
- Observable：時間に沿ったイベント・値を表現。
- LINQ風演算子：Whereは絞り込み、Selectは変換、Mergeは合流、Zipは順番に値を組み合わせ、Throttleは後続に置き換わった値を抑制します。
- Scheduler：実行コンテキストを指定します。UnityオブジェクトやUIへのアクセスはメインスレッドで行います。
- MonoBehaviour、UIイベント、Unity固有のObservableと連携します。

複雑なイベント処理を簡潔に構成できますが、演算子や購読寿命の理解が必要です。長すぎる処理パイプラインや意図しないホットストリーム購読は理解を難しくします。適切に処理を分割し、意味を名前で示しましょう。

## 導入とイベント変換
プロジェクトで使用するUnityに対応した[UniRx](https://github.com/neuecc/UniRx)を公式手順で導入します。using UniRxと必要に応じてusing UniRx.Triggersを追加します。以下はButtonを割り当てたMonoBehaviour内で使う例です。

~~~csharp
using UniRx;
using UniRx.Triggers;
using UnityEngine;
using UnityEngine.UI;

// Inside MonoBehaviour Start(), with assigned Button field:
button.OnClickAsObservable()
    .Subscribe(_ => Debug.Log("Button clicked"))
    .AddTo(this);

Observable.EveryUpdate()
    .Where(_ => Input.GetMouseButtonDown(0))
    .Subscribe(_ => Debug.Log("Mouse clicked"))
    .AddTo(this);

this.OnCollisionEnterAsObservable()
    .Subscribe(c => Debug.Log(c.gameObject.name))
    .AddTo(this);
~~~

Whereは毎フレームのログではなく対象クリックだけを抽出します。AddTo(this)は関連オブジェクトが破棄されたとき購読を解除します。衝突イベントにはCollider、Rigidbodyなど適切な設定が必要です。

## 演算子と時間制御
TimeSpanのためusing Systemを追加します。

~~~csharp
Observable.EveryUpdate()
    .Where(_ => Input.GetMouseButtonDown(0))
    .Delay(TimeSpan.FromSeconds(1))
    .Subscribe(_ => Debug.Log("One second after click"))
    .AddTo(this);

var a = Observable.Interval(TimeSpan.FromSeconds(1));
var b = Observable.Interval(TimeSpan.FromSeconds(2));
a.Merge(b)
    .Subscribe(x => Debug.Log(x))
    .AddTo(this);
~~~

Delayは各イベントを1秒遅らせ、Mergeは独立したIntervalの出力を合流します。時刻をそろえるわけではありません。ペアが必要ならZipを使います。Whereでフィルタリング、Selectで値の変換ができます。検索フィールドのデバウンスにもThrottleが便利です。ポーズ中のUI処理にはスケール有無を検討します。

## スレッド制御
純粋な計算はバックグラウンドで実行できます。ObserveOnMainThreadで結果をメインスレッドへ戻し、UIを更新します。UI Textを割り当てたコンポーネント内の例：

~~~csharp
Observable.Start(() => LongRunningOperation())
    .ObserveOnMainThread()
    .Subscribe(result => uiText.text = result,
               ex => Debug.LogException(ex))
    .AddTo(this);
~~~

バックグラウンド関数ではUnity APIオブジェクトを読み書きしません。Disposeは以降の購読者への通知を止めますが、内部の長時間CPU処理まで必ずキャンセルするとは限りません。

## 購読寿命の管理
CompositeDisposableで複数の購読を管理します。パネルの一時無効化でClearし、再有効化時に購読し直し、破棄時にDisposeします。

~~~csharp
using UniRx;
using UnityEngine;
using UnityEngine.UI;

public class RxPanel : MonoBehaviour
{
    [SerializeField] private Button button;
    private readonly CompositeDisposable active = new CompositeDisposable();

    void OnEnable()
    {
        button.OnClickAsObservable()
            .Subscribe(_ => Debug.Log("Click"))
            .AddTo(active);
    }
    void OnDisable() { active.Clear(); }
    void OnDestroy() { active.Dispose(); }
}
~~~

AddTo(this)は通常破棄まで有効で、プールされたGameObjectを無効化するだけでは購読終了になりません。Disposeや適切な寿命ヘルパーで確実に解除します。再有効化の繰り返し、破棄、エラー、シーン退出後の非同期結果をテストします。

新規プロジェクトではパッケージの保守状況とUnityバージョンとの互換性を確認します。どのリアクティブライブラリでもストリームと寿命管理の考え方は共通です。
