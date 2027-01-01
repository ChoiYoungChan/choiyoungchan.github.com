---
layout: single
lang: ja
locale: ja-JP
title: "Unity Frame Debugger入門：Draw Callとレンダリング異常の調査"
excerpt: "描画順、マテリアル、シェーダー、Render Target、バッチングを確認し表示・性能問題を調査します。"
description: "描画順、マテリアル、シェーダー、Render Target、バッチングを確認し表示・性能問題を調査します。"
permalink: /ja/unity/frame-debugger/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-06-20
last_modified_at: 2027-01-01
---

## Frame Debuggerの役割

Frame Debuggerは表示中フレームの描画処理をキャプチャし、個々のイベントを順にたどって中間画像やRender Stateを確認するツールです。どの処理でオブジェクトが消えるか、Render Targetが変わるか、余分な描画命令が生じるかを調べられます。Profilerの時間計測とは目的が異なり、イベント数だけでGPU処理時間を判断することはできません。

## キャプチャ手順

1. 対象プロジェクトとシーンを開きます。
2. Window > Analysis > Frame Debuggerを選択します。
3. Enableをクリックし、現在の描画フレームをキャプチャして段階的に確認します。

![Frame Debuggerのイベント選択・中間描画結果・イベント詳細を確認する流れ](/assets/images/localized/frame-debugger-workflow.svg)

*実際のUnity画面ではなく、仕組みを説明する模式図です。*

具体的な画面構成、対象選択、オブジェクト確認機能はエディターとレンダーパイプラインのバージョンで異なります。左側でイベントを選び、イベント階層、Material、Shader/Pass、Texture、出力Attachmentなどの詳細を確認します。前後イベントを切り替え、どの変化が起きたか比較します。対応する場合はイベントのオブジェクト選択機能でシーン内の対象を特定します。

## イベントの読み方

| 項目 | 意味 |
|---|---|
| Draw Event | 描画された形状またはオブジェクトのグループ |
| Material・Shader Pass | 選択された描画ロジック、プロパティ |
| Render Target | このPassが書き込むColor/Depth Attachment |
| 描画順・Blend | 後の描画が前の表示に重なる、混ざる、隠す動作 |
| Batch・Instance情報 | オブジェクトがまとめられる・分かれる理由 |

## 活用例

### 描画イベントが多すぎる

多数の小物やマテリアル切り替えを調べます。同じMesh/Materialは対応するGPU Instancingを利用できる場合があります。互換性のあるSRP描画はバッチングでCPU負荷を削減できます。異なるShader Variant、個別プロパティ、Passがグループ化を妨げていないか確認します。すべてのDraw Callが問題とは限らないので、Profilerで実性能を測定します。

### 意図しないマテリアルやシェーダー

対象を最初に描画するイベントを探し、Shader名、Pass、Material、Texture、パイプラインを確認します。マゼンタ色なら欠落・非互換シェーダーが疑われます。まったく描画されない場合はCameraのCulling Mask、レイヤー、Clipping、Renderer状態も比較します。

### 透明オブジェクトの順序異常

不透明・透明・UIの描画を順に確認します。Render Queue、Surface Type、Blend、Depth設定を調べます。透明描画のソートは形状やオブジェクト中心の影響も受けるので、対象を特定する前にシーン全体の順序を強制変更しないようにします。

## 検証

設定を一つ変更して同一視点で再キャプチャし、イベントと中間出力を比較します。対象ビルドでCPU/GPU Profilerの計測も行い、通常性能の測定前はFrame Debuggerを無効にします。
