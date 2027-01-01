---
layout: single
lang: ja
locale: ja-JP
title: "UE4 Actor入門：コンポーネント、生成、イベント処理"
excerpt: "Actor・Pawn・Characterの違い、BlueprintとC++での生成、コンポーネントとイベントを理解します。"
description: "Actor・Pawn・Characterの違い、BlueprintとC++での生成、コンポーネントとイベントを理解します。"
permalink: /ja/ue4/actor/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-08-13
last_modified_at: 2027-01-01
---

## 1. Actorとは
Unreal Engine 4ではワールドに配置・生成できるオブジェクトの基本単位がActorです。キャラクター、背景オブジェクト、ライト、カメラなどが該当します。ルートScene Componentがあれば位置・回転・スケールを持ち、ライフサイクルとイベント、コンポーネントの組み合わせ、継承を利用できます。すべてのUObjectがActorというわけではありません。

## 2. Actorの主な種類
| クラス | 役割 |
| --- | --- |
| Actor | ワールドオブジェクトの基底 |
| Pawn | ControllerがPossessできるActor |
| Character | 移動、カプセル、スケルタルメッシュを持つPawn |
| PlayerController | 入力処理とPawnの制御 |
| GameMode | ゲームルールを定義し、権限側に存在 |
| HUD | プレイヤーの情報表示 |

Pawnが必ず移動するとは限らず、CharacterはPawnの一種です。

## 3. 生成と構成
- Content BrowserでBlueprint Class > Actorを作成し、Place Actorsまたはドラッグ操作でレベルに配置します。
- ComponentsパネルでStatic Meshやコリジョンを追加します。C++ではコンストラクタでデフォルトサブオブジェクトを生成し、Scene Componentをルートへ接続します。
- BlueprintのEvent GraphまたはC++コールバックでBeginPlay、Overlap、Timerなどを処理します。不要なTickは有効にしません。
- Actor間の通信は参照、型確認を行うCast、Interface、Delegateを用途に応じて使います。

実行時の生成はBlueprintのSpawn Actor From ClassまたはC++のUWorld::SpawnActorを利用し、クラスとTransformを指定します。生成できない場合はnullを処理します。

## 4. 使用例
### 移動する足場
1. Actor Blueprintを作成しStatic Meshを追加します。
2. Timelineノードに0から1のFloat Curveを設定します。
3. 値を使って始点と終点の位置を補間します。
4. イベントでTimelineを再生・逆再生し、コリジョンやCharacterとの動作をテストします。

### プレイヤーキャラクター
1. Character Blueprintを作成し、内蔵Skeletal MeshとAnimation Blueprintを設定します。
2. Project Settingsで従来のAction MappingとAxis Mappingを設定します。
3. Event GraphまたはC++で移動とジャンプをバインドします。
4. GameModeのDefault Pawnまたは配置したインスタンスのPossessを設定し、Play in Editorで移動・衝突・カメラを確認します。

UE5のEnhanced Inputでは従来の入力設定に代えてMapping ContextとInput Actionを使用する構成があります。ActorやComponentの基本概念は変わりません。

## 実践のポイント
再利用する機能はComponentに分け、継承を過度に深くしません。参照は使用前に検証し、単独Actorのテストレベルで問題を切り分けます。[Epic公式Actorドキュメント](https://dev.epicgames.com/documentation/en-us/unreal-engine/actors-in-unreal-engine)も参考になります。
