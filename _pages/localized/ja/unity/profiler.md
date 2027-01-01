---
layout: single
lang: ja
locale: ja-JP
title: "Unity Profilerで負荷を分析し、処理のボトルネックを特定する"
excerpt: "フレームを記録し、CPU・GPU・メモリを確認して推測ではなく実測で最適化します。"
description: "フレームを記録し、CPU・GPU・メモリを確認して推測ではなく実測で最適化します。"
permalink: /ja/unity/profiler/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-11
last_modified_at: 2027-01-01
---

## まず測定する

原因がわからない最適化は難しいものです。Profilerではフレーム時間、スクリプト呼び出し回数、描画、物理、メモリ割り当てなどを調べられます。実行時サンプルを計測するツールであり、理論上の計算量を求めるものではありません。

60fpsのフレーム予算は約16.67ms、30fpsでは約33.33msです。継続するCPU/GPUボトルネックと一時的な割り当てスパイクでは対応が異なります。

## 開いて記録する

Window > Analysis > Profilerを開きます。元の画像はUnity 2021.3.8のため、他バージョンではメニュー配置が異なる場合があります。

![Profilerウィンドウを開く](https://user-images.githubusercontent.com/40765022/207870293-3eb06bd6-2e37-4787-9e86-62d9b6a987a0.png)

計測対象を設定し、赤いRecordボタンを有効にしてPlayモードを実行するか、対象端末のDevelopment Buildに接続して負荷を記録します。

![録画ボタンと実行時のサンプル](https://user-images.githubusercontent.com/40765022/207870305-8c2db652-de73-40e4-a91c-0aab04a2d426.png)

## 問題フレームを調べる

大きなピークのあるフレームを選び、通常フレームと比較します。最大ピークは有力な手がかりですが、初期化や計測固有の負荷の可能性もあります。

![フレーム時間のピーク](https://user-images.githubusercontent.com/40765022/207870299-e1f59d5a-2beb-47da-b775-e35b31f47b03.png)

CPU UsageのTimelineでメイン・ワーカースレッドを確認し、HierarchyでTotalとSelfを比較します。Rendering、Physics、Memoryの各モジュールでも原因を絞ります。

![選択フレームの詳細情報](https://user-images.githubusercontent.com/40765022/207870309-8e68abf1-eea3-45e7-8d7e-f7127ab88229.png)

* 処理時間の長いメソッド：呼び出し元と回数を調べて繰り返し処理を減らす。
* GC.Allocのピーク：割り当て箇所、バッファ、オブジェクトの寿命を確認。
* Rendering/GPUボトルネック：描画イベント、オーバードロー、Draw Call、対応環境でのGPU時間を調査。
* 物理負荷：Colliderの複雑さ、ステップ時間、有効ペアを点検。

## 改善の検証

再現できるゲームプレイで基準計測し、原因を一つ変更して同一端末、シーン、期間、設定で再計測します。単一の最速フレームではなく通常値と高パーセンタイルを比較しましょう。Deep Profileは詳細計測の負荷があるため、計測値をそのまま製品ビルドの速度と同一視しないようにします。Editorだけでなく対象端末でも確認してください。

[Unity Profiler Window資料（旧韓国語版）](https://docs.unity3d.com/kr/2018.4/Manual/ProfilerWindow.html)
