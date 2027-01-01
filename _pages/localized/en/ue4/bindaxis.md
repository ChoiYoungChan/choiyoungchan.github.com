---
layout: single
lang: en
locale: en-US
title: "UE4 BindAxis: analog and keyboard movement with correct scaling"
excerpt: "Map continuous input values to camera-relative movement through Character Movement."
description: "Map continuous input values to camera-relative movement through Character Movement."
permalink: /en/ue4/bindaxis/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-10-23
last_modified_at: 2027-01-01
---

## What is BindAxis?
BindAxis associates a continuous input value with a gameplay function: joystick tilt, mouse delta or keyboard movement. Like an accelerator pedal, changing the input changes the requested behavior's intensity. Unlike discrete BindAction, an axis binding can be evaluated every input update even when the value is zero.

The examples use UE4's legacy input system.

## 1. Configure an axis mapping
In Project Settings > Input > Axis Mappings create MoveForward. Assign W scale +1, S scale −1; optionally assign a gamepad left-stick Y axis. A stick generally returns values between −1 and +1, depending on its tilt. Several mapped keys can contribute to the same axis value. The returned value is input magnitude, not a velocity in centimeters per second.

## 2. Bind and implement
In your existing AMyCharacter header declare MoveForward(float Value) and override SetupPlayerInputComponent. In the source file (include the relevant Character, Controller, InputComponent and rotation math headers):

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

The mapping name must match Project Settings, this refers to the character instance, and the member-function signature takes float. The yaw-only rotation creates a horizontal camera-relative direction rather than trying to move into the air when the camera tilts. For right/left movement create another mapping and use EAxis::Y.

## 3. Analog speed
CharacterMovement interprets input scale together with acceleration, current movement mode and MaxWalkSpeed. To configure a maximum walking speed, for example during character initialization:

~~~cpp
GetCharacterMovement()->MaxWalkSpeed = 500.0f;
~~~

Use GameFramework/CharacterMovementComponent.h and pass the normalized axis scale (not Value × 500) to AddMovementInput. Supplying centimeters per second as the scale is a common mistake; movement input will usually be limited by downstream movement processing, losing analog control.

## Verification
Test zero input, W/S individually and together, half-stick and full-stick, and movement with the camera rotated. Configure dead zones or use the nearly-zero check to avoid analog drift. Log the axis value temporarily when a binding appears not to work. Check possession and mapping names first.

For press/release behavior see [BindAction](/ue4/bindaction/). UE5 projects using Enhanced Input should bind an axis-valued Input Action and read FInputActionValue in the handler.
