---
layout: single
lang: ja
locale: ja-JP
title: "UE4 Character入門：移動、プレイヤー入力、アニメーション連携"
excerpt: "Character Movement、従来のInput Mapping、アニメーション状態、高度な機能の設定を解説します。"
description: "Character Movement、従来のInput Mapping、アニメーション状態、高度な機能の設定を解説します。"
permalink: /ja/ue4/character/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-08-18
last_modified_at: 2027-01-01
---

## 1. Characterとは
UE4のACharacterはAPawnを継承し、カプセルコリジョン、Skeletal Mesh、CharacterMovementComponentを備えています。歩行、走行、ジャンプなどの移動機能を実装しやすく、アニメーションとControllerからの入力を統合できます。三人称、 一人称、プラットフォーマー、探索型ゲームなどで利用します。

## 2. クラス作成と設定
UE4エディターのFile > New C++ ClassでCharacterを親に設定し、名前を付けて作成します。あるいはContent BrowserのBlueprint Class > Characterから生成し、Blueprint Editorを開きます。

内蔵Skeletal Meshにキャラクターのモデルを指定し、対応するAnimation Blueprintを割り当てます。カプセルのサイズをゲーム上の衝突範囲に合わせ、Character MovementでMax Walk Speed、Jump Z Velocity、回転設定などを調整します。GameModeでDefault Pawnを指定し、ControllerによるPossessも確認します。

## 3. プレイヤー移動
Project Settings > InputでMoveForward、MoveRightのAxis MappingとJumpのAction Mappingを設定します。以下はUE4の従来入力システムです。ヘッダーにはMoveForwardとMoveRightを宣言し、必要に応じて実装側にComponents/InputComponent.hを含めます。

```c++
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

void AMyCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);

    PlayerInputComponent->BindAxis("MoveForward", this, &AMyCharacter::MoveForward);
    PlayerInputComponent->BindAxis("MoveRight", this, &AMyCharacter::MoveRight);
    PlayerInputComponent->BindAction("Jump", IE_Pressed, this, &AMyCharacter::Jump);
}

void AMyCharacter::MoveForward(float AxisValue)
{
    AddMovementInput(GetActorForwardVector(), AxisValue);
}

void AMyCharacter::MoveRight(float AxisValue)
{
    AddMovementInput(GetActorRightVector(), AxisValue);
}
```

移動関数は軸の値でスケーリングした方向ベクトルを送信します。CharacterMovementが加速・衝突・移動モードを処理します。この例の方向はActor基準です。カメラ基準の場合はControl RotationのYawから前方・右方を算出します。ジャンプの高さを押下時間に応じて変えたいなら解除時にACharacter::StopJumpingもバインドします。

BlueprintではInputAxisにAdd Movement Input、InputAction JumpにJumpとStop Jumpingを接続します。UE5のEnhanced Inputを使う場合はInput Mapping ContextとInput Actionを構成します。

## 4. アニメーションの統合
1. キャラクターのSkeletonを選択してAnimation Blueprintを作成し、Meshに指定します。
2. AnimGraphのState Machineに待機・歩行/走行・ジャンプ・着地を設定します。
3. Velocityから速度、IsFallingから空中状態を算出し、遷移条件に利用します。
4. Animation Notifyで足音などを同期できます。ゲーム上重要な判定は見た目のイベントと分離して検証します。

## 5. 高度な機能
CharacterMovementでは独自の移動モードを実装できます。Animation MontageやParticleで特殊能力の演出が可能です。AIController、Behavior Tree、Blackboardを組み合わせればAIキャラクターの制御にも使えます。レプリケーションが必要なら、ローカル動作だけでなくサーバーと複数クライアントで検証します。

## 不具合の確認手順
入力イベントが発火しても動かない場合はPossess、Mapping名、カプセルコリジョン、移動モード、入力値を確認します。移動しているのにアニメーションしない場合はMesh、Animation Blueprint、状態パラメータを確認します。移動と表示の問題を分けて調べると原因を絞りやすくなります。

- [Epic公式Characterドキュメント](https://dev.epicgames.com/documentation/en-us/unreal-engine/characters-in-unreal-engine)
