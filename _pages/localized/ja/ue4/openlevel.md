---
layout: single
lang: ja
locale: ja-JP
title: "UE4 OpenLevel：マップ遷移、Level Streaming、Seamless Travel"
excerpt: "BlueprintやC++によるマップ読み込み、絶対トラベルとマルチプレイヤーのシームレストラベルの違い。"
description: "BlueprintやC++によるマップ読み込み、絶対トラベルとマルチプレイヤーのシームレストラベルの違い。"
permalink: /ja/ue4/openlevel/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-10-23
last_modified_at: 2027-01-01
---

## OpenLevelとは
UE4のUGameplayStatics::OpenLevelは現在のワールドを終了して別のレベル（マップ）を読み込みます。ステージ間移動、メニュー切り替え、別のカットシーン環境からの復帰などに使えます。演劇の舞台切り替えに似ており、以前のワールドに属するオブジェクトの多くは自動で保持されません。

## BlueprintとC++での利用
BlueprintでOpen Level (by Name)ノードを追加し、ボタンや完了イベントに接続します。Level Nameに存在するマップを指定します。詳細ピンからAbsolute、Optionsを確認できます。

C++の場合：

~~~cpp
#include "Kismet/GameplayStatics.h"

// Actorまたは有効なWorld Contextを持つオブジェクト内
UGameplayStatics::OpenLevel(
    this, FName("NewLevelName"), true,
    FString("Option1=Value1?Option2=Value2"));
~~~

引数はWorld Context、レベル名、bAbsolute、URL Optionsです。bAbsoluteは既存オプションをリセットするかどうかを制御します。Seamless Travelを有効にする指定ではありません。有効なマップ名・パッケージパスを指定し、パッケージビルドに対象マップが含まれるようCooking設定を確認します。

## ネットワークゲームのSeamless Travel
クライアントとの接続を維持しながらマップを切り替えるにはGameModeのbUseSeamlessTravelを設定し、適切なServerTravel（UWorld::ServerTravel）を利用します。Transition Mapにより複数ワールドの同時メモリ使用量を抑えられます。どのActorが保持されるかはトラベルの仕組みと設定によって決まり、プレイヤーのTransformや任意のワールド状態が自動的に保持されるとは限りません。必要な状態は明示的に設計します。

滑らかなフェードやローディングUIは独立した表示機能であり、bAbsoluteやSeamless Travelの自動機能ではありません。シングルプレイヤーのOpenLevel間で状態を保持するにはセッションデータをGameInstance、永続データをSaveGameへ保存し、新しいレベルのオブジェクトを構築します。

## Level Streamingとの違い
| 手段 | 動作 | 用途 |
| --- | --- | --- |
| OpenLevel | 別ワールドを読み込む | メニュー・新ステージ・別マップ |
| Level Streaming | 現ワールド内のサブレベルをロード/解除 | 広い空間・部分的な環境変更 |
| Seamless Server Travel | ネットワークセッションのマップ遷移 | マルチプレイヤーのマップ変更 |

要件に適した最小の仕組みを選びます。Level Streamingは一部領域だけを更新できる一方で、ライフサイクル管理が必要です。

## テスト
Play in Editorとパッケージビルドで遷移を確認します。パッケージのみ失敗する場合はCooking対象と正確なマップ名を確認します。必要な状態を遷移前に保存し、新ワールドのBeginPlayを確認します。マルチプレイヤーではサーバー・クライアントのトラベルを個別に検証します。

[Epic公式マルチプレイヤートラベル資料](https://dev.epicgames.com/documentation/en-us/unreal-engine/travelling-in-multiplayer-in-unreal-engine)。
