---
layout: single
lang: en
locale: en-US
title: "UE4 BindAction: discrete input events and variable-height jumping"
excerpt: "Bind legacy input actions to character functions, including press and release behavior."
description: "Bind legacy input actions to character functions, including press and release behavior."
permalink: /en/ue4/bindaction/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-10-23
last_modified_at: 2027-01-01
---

## What is BindAction?
BindAction connects a discrete player input, such as pressing Space or a mouse button, to a gameplay function. The named input mapping separates the physical key from gameplay behavior. A different controller key can trigger the same action without changing the C++ function.

This article uses UE4's legacy input system. UE5 projects may use Enhanced Input with Input Actions, Mapping Contexts and trigger events instead.

## 1. Configure input
In Project Settings > Input > Action Mappings add an entry Jump, then choose Space Bar. Additional keyboard or gamepad keys can be mapped to the same action.

Inside the overridden SetupPlayerInputComponent, bind the action name, event type, current object and function.

## 2. Corrected minimal character example
The derived class must have a distinct name rather than inheriting a class from itself. Use your module's actual API macro. In MyCharacter.h:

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

In MyCharacter.cpp:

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

"Jump" is the mapping name, IE_Pressed/IE_Released are the events, this points to the object, and the final argument specifies the member function.

## 3. Variable-height jump
ACharacter supports sustained jump input using JumpMaxHoldTime. A positive hold time in the character settings allows a held jump to differ from a short tap; StopJumping at release ends the hold. Tune Jump Z Velocity, Gravity Scale and Jump Max Hold Time in the relevant Character settings. This is preferable to calling LaunchCharacter every Tick while the button remains held, which may cause excessive acceleration and frame-rate-dependent behavior.

## Test
Ensure the correct character is possessed, the mapping name matches exactly, and Play in Editor receives keyboard focus. Add a log to each handler temporarily: one press and release should produce corresponding events, then remove noisy output. Compare tap and sustained press at different frame rates.

For continuous inputs such as movement use [BindAxis](/ue4/bindaxis/).
