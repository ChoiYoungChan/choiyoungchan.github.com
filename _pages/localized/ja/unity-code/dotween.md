---
layout: single
lang: ja
locale: ja-JP
title: "Unity DOTween：Transform、色、UI、Sequenceのアニメーション"
excerpt: "DOTweenのショートカット、イージング、Sequence、寿命管理でUnityアニメーションを構築します。"
description: "DOTweenのショートカット、イージング、Sequence、寿命管理でUnityアニメーションを構築します。"
permalink: /ja/unity-code/dotween/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-02-15
last_modified_at: 2027-01-01
---

## 概要
Tweeningは位置・回転・拡大率・マテリアル色・UI透明度などを開始値から終了値へ時間をかけて補間する技法です。DOTweenはこうしたコードベースのアニメーションを少ない記述で構築できます。

## 特徴と長所
- Transform、Material、Text、UIなどを扱うチェーン可能なAPI。
- 遅延、時間、ループ、イージング、コールバック、再生制御。
- 複数動作を順次または同時に組み合わせるSequence。
- timeScaleに従う更新と独立更新を選択でき、ゲーム停止中のUIにも活用可能。
- 最適化された実装と豊富な資料があります。ただし同時Tween数、コールバック、割当が性能へ影響するためProfilerで測定します。

## 導入とショートカット
公式パッケージからDOTweenを導入し、使用するモジュールのセットアップを行いusing DG.Tweeningを追加します。既定値では自動初期化され、明示的な設定にはDOTween.Initを利用できます。

~~~csharp
using UnityEngine;
using DG.Tweening;

// In a MonoBehaviour method:
transform.DOMove(new Vector3(10, 0, 0), 1f);
transform.DORotate(new Vector3(0, 180, 0), 1f);
transform.DOScale(Vector3.one * 2f, 1f);

// Renderer material instance color; manage material lifetime separately.
GetComponent<Renderer>().material.DOColor(Color.red, 1f);

// CanvasGroup field assigned through Inspector:
canvasGroup.DOFade(0f, 1f);
~~~

DOMoveは(10,0,0)というワールド座標の目標位置であり、現在位置から10を足す動作ではありません。ローカル座標ならDOLocalMoveを使います。DORotateは目標角、DOScaleは絶対スケールの目標値であり、必ずしも現在の2倍ではありません。DOColorはMaterialの色、CanvasGroup.DOFadeはアルファを変更します。renderer.materialへのアクセスはMaterialインスタンスを生成する場合があるので、繰り返し使うなら保持・管理します。UI連携には対応モジュールが必要です。

## Sequenceとイージング
Appendで前の動作の後に追加し、Joinで直前の追加と同時開始します。SetEaseで補間進行を指定し、OutBackは一度行き過ぎて戻り、Linearは一定速度に適します。

~~~csharp
using UnityEngine;
using DG.Tweening;

public class PanelAnimation : MonoBehaviour
{
    [SerializeField] CanvasGroup canvasGroup;
    private Sequence animation;

    public void Show()
    {
        animation?.Kill();
        canvasGroup.alpha = 0f;
        transform.localScale = Vector3.one * 0.9f;
        animation = DOTween.Sequence()
            .Append(canvasGroup.DOFade(1f, 0.25f))
            .Join(transform.DOScale(1f, 0.25f).SetEase(Ease.OutBack))
            .SetUpdate(true)
            .SetLink(gameObject);
    }
    void OnDisable()
    {
        animation?.Kill();
        animation = null;
    }
}
~~~

フェードとスケールを同時に再生します。Showの再実行時は前のSequenceを終了します。SetUpdate(true)はtimeScaleに依存せず、ポーズメニュー等に便利です。ゲーム内タイマーが停止中でもアニメーションが完了するため意図的に使います。

## 寿命とデバッグ
通常の完了済みTweenはauto-killされる場合がありますが、長時間・ループ・無効化・置換されたTweenは所有管理が必要です。参照を保持し、置換時にKillするかSetLinkでGameObjectと関連付けます。Sequence内部の子Tweenのリンクだけで親全体が管理されるとは限りません。無関係なTweenをまとめて終了しないようにします。

Updateごとに新しいTweenを作るのではなく入力イベントや状態遷移から開始します。動作しない場合はモジュール設定、対象の存在、scaled timeがゼロか確認します。ワールド/ローカル座標、目標プロパティ、同一値を操作する別Tweenとの競合も調べます。

[DOTween公式資料](https://dotween.demigiant.com/documentation.php)。
