---
layout: single
lang: ja
locale: ja-JP
title: "UE4 BindAxis：アナログ入力とキーボード移動の正しいスケーリング"
excerpt: "連続入力の軸値をCharacter Movementでカメラ基準の移動に変換する方法。"
description: "連続入力の軸値をCharacter Movementでカメラ基準の移動に変換する方法。"
permalink: /ja/ue4/bindaxis/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-10-23
last_modified_at: 2027-01-01
---

## BindAxisとは
BindAxisはジョイスティックの傾き、マウスの移動、キーボードの移動入力など連続的な値を動作関数へ接続します。車のアクセルと同様に、入力の大きさに応じて動作の強さを変えられます。離散的なBindActionと違い、入力がゼロの場合にも入力更新ごとに評価されることがあります。

ここではUE4の従来入力システムを使います。

## 1. Axis Mappingの設定
Project Settings > Input > Axis MappingsにMoveForwardを作成し、Wを+1、Sを−1に設定します。必要に応じてゲームパッド左スティックのY軸を追加します。通常スティックは傾きに応じて−1から+1を返します。複数キーが同じ軸の値に加算される場合もあります。この値は入力の大きさであり、cm/sの速度ではありません。

## 2. バインドと実装
既存のAMyCharacterのヘッダーにMoveForward(float Value)とSetupPlayerInputComponentのオーバーライドを宣言します。ソース側でCharacter、Controller、InputComponent、回転計算に必要なヘッダーをincludeします。

~~~cpp
void AMyCharacter::SetupPlayerInputComponent(
    UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    PlayerInputComponent->BindAxis(
        "MoveForward", this, &AMyCharacter::MoveForward);
}

void AMyCharacter::MoveForward(float Value)
{
    if (Controller && !FMath::IsNearlyZero(Value))
    {
        const FRotator Rotation = Controller->GetControlRotation();
        const FRotator YawRotation(0, Rotation.Yaw, 0);
        const FVector Direction =
            FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X);
        AddMovementInput(Direction, FMath::Clamp(Value, -1.f, 1.f));
    }
}
~~~

マッピング名はProject Settingsと一致させ、thisはCharacterインスタンス、メンバー関数はfloatを受け取ります。Yawだけを使うことでカメラが上下を向いても水平なカメラ基準の移動方向を計算できます。左右移動は別マッピングを用意しEAxis::Yを使います。

## 3. アナログ入力による速度
CharacterMovementが入力値と加速度、移動モード、MaxWalkSpeedを組み合わせて移動量を計算します。例えば初期化時に最大歩行速度を設定します。

~~~cpp
GetCharacterMovement()->MaxWalkSpeed = 500.0f;
~~~

GameFramework/CharacterMovementComponent.hをincludeし、AddMovementInputへは正規化された軸のスケール値を渡します（Value × 500ではありません）。cm/sの速度をスケールとして渡すと後段の処理で制限され、アナログ制御が機能しなくなる場合があります。

## 検証
ゼロ入力、W/S単独・同時、スティックの半分・最大、カメラ回転時の移動を確認します。デッドゾーンや微小値の判定でスティックのドリフトを防ぎます。入力が届かない場合は一時ログで軸値を見て、Possessとマッピング名を最初に確認します。

押下・解除は[BindAction](/ue4/bindaction/)を参照してください。UE5のEnhanced Inputでは軸型Input Actionをバインドし、ハンドラーでFInputActionValueを読み取ります。
