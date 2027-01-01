---
layout: single
lang: en
locale: en-US
title: "UE4 Character: movement, player input and animation integration"
excerpt: "Configure Character Movement, legacy input mappings, animation states and advanced gameplay features."
description: "Configure Character Movement, legacy input mappings, animation states and advanced gameplay features."
permalink: /en/ue4/character/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-08-18
last_modified_at: 2027-01-01
---

## 1. What is Character?
UE4's ACharacter extends APawn with a capsule collision component, skeletal mesh and CharacterMovementComponent. It is a convenient basis for walking, running, jumping and other movement modes. Animation integration gives visible feedback, while a controller supplies input. Common uses include third-person adventures, first-person movement, platformers and exploration.

## 2. Create and configure
In UE4 open File > New C++ Class, select Character as the base, enter a name, and generate the class. Or right-click Content Browser, select Blueprint Class > Character and open the new Blueprint.

Configure the built-in Skeletal Mesh; assign a compatible Animation Blueprint; set capsule dimensions to match gameplay collision; tune Max Walk Speed, Jump Z Velocity and rotation settings in Character Movement. Choose the appropriate default pawn in GameMode and ensure the desired controller possesses it.

## 3. Player movement
Set MoveForward and MoveRight axis mappings and a Jump action in Project Settings > Input. The following example uses UE4's legacy input system. Declare MoveForward and MoveRight in your character header, and include Components/InputComponent.h in the implementation when necessary.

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

The movement functions submit a directional input vector scaled by the axis value. CharacterMovement applies acceleration, collision and movement modes. Note that this sample moves along actor-relative directions; camera-relative navigation should derive forward/right vectors from control yaw. Bind jump release to ACharacter::StopJumping as needed for variable jump height.

In Blueprint, use InputAxis events with Add Movement Input and InputAction Jump with Jump / Stop Jumping. UE5 templates using Enhanced Input instead configure an Input Mapping Context and Input Action assets.

## 4. Animation
1. Create an Animation Blueprint for the character's skeleton and assign it to the mesh.
2. In the AnimGraph use a State Machine for idle, walk/run, jump and land.
3. Derive a speed parameter from velocity and an in-air flag from IsFalling; use these for transitions.
4. Add animation notifies for footsteps or other synchronized effects. Gameplay-critical outcomes should be validated separately from cosmetic events.

## 5. Advanced uses
CharacterMovement supports custom movement modes for special locomotion. Animation Montages and particle effects help represent special abilities. AIController, Behavior Trees and Blackboards can control AI characters. A replicated character should be tested with separate server and clients rather than assuming local success proves network behavior.

## Diagnostic checklist
If input fires but the character does not move, check possession, mapping names, capsule collision, movement mode and whether input is nonzero. If the character moves without animation, check its skeletal mesh, Animation Blueprint class and state parameters. This separation makes it much easier to distinguish a movement defect from an animation defect.

- [Epic Character documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/characters-in-unreal-engine)
