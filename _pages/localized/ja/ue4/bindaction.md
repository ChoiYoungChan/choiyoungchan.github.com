---
layout: single
lang: ja
locale: ja-JP
title: "UE4 BindAction：離散入力イベントと可変ジャンプ"
excerpt: "従来のAction MappingをCharacterの関数にバインドし、押下・解除を利用する例を紹介します。"
description: "従来のAction MappingをCharacterの関数にバインドし、押下・解除を利用する例を紹介します。"
permalink: /ja/ue4/bindaction/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-10-23
last_modified_at: 2027-01-01
---

## BindActionとは
BindActionはSpaceキーやマウスボタンの押下など離散的な入力イベントをゲーム内の関数と接続します。入力マッピング名を利用することで物理キーと動作を分離し、別のゲームパッドのボタンでもC++を変更せず同じ動作を呼び出せます。

ここではUE4の従来の入力システムを利用します。UE5の構成によってはEnhanced InputのInput Action、Mapping Context、Trigger Eventを使います。

## 1. 入力設定
Project Settings > Input > Action MappingsでJumpを追加し、Space Barを設定します。別キーやゲームパッドも同じActionに割り当てられます。

SetupPlayerInputComponentのオーバーライド内で、マッピング名、イベント種別、現在のオブジェクト、関数を指定します。

## 2. 修正済みの最小Character例
派生クラスが自分自身を継承しないよう、異なるクラス名を使用します。APIマクロは実際のモジュール名に合わせます。MyCharacter.h：

~~~cpp
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "MyCharacter.generated.h"

UCLASS()
class MYPROJECT_API AMyCharacter : public ACharacter
{
    GENERATED_BODY()
protected:
    virtual void SetupPlayerInputComponent(
        UInputComponent* PlayerInputComponent) override;
    void OnJumpPressed();
    void OnJumpReleased();
};
~~~

MyCharacter.cpp：

~~~cpp
#include "MyCharacter.h"
#include "Components/InputComponent.h"

void AMyCharacter::SetupPlayerInputComponent(
    UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    PlayerInputComponent->BindAction(
        "Jump", IE_Pressed, this, &AMyCharacter::OnJumpPressed);
    PlayerInputComponent->BindAction(
        "Jump", IE_Released, this, &AMyCharacter::OnJumpReleased);
}

void AMyCharacter::OnJumpPressed()
{
    Jump();
}
void AMyCharacter::OnJumpReleased()
{
    StopJumping();
}
~~~

Jumpはマッピング名、IE_Pressed/IE_Releasedはイベント、thisは対象オブジェクト、最後の引数はメンバー関数です。

## 3. 可変ジャンプ
ACharacterのJumpMaxHoldTimeを利用します。Character設定で正の保持時間を指定すると、長押しと短い押下でジャンプが異なるようにできます。ボタン解除時にStopJumpingで終了します。Jump Z Velocity、Gravity Scale、Jump Max Hold Timeなどを調整します。毎TickのLaunchCharacterで力を加え続ける方法は過剰な加速やフレームレート依存の動作を招くため避けます。

## テスト
目的のCharacterがPossessされ、マッピング名が完全に一致し、Play in Editorにキーボードフォーカスがあることを確認します。ハンドラーに一時的なログを追加し、一回の押下と解除が対応することを確認し、不要なログを消します。短い押下・長押しを異なるフレームレートで比較します。

移動のような連続入力は[BindAxis](/ue4/bindaxis/)を使います。
