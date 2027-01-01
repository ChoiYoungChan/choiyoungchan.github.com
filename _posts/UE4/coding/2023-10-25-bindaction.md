---
title:  "[UE4] 언리얼엔진에서 BindAction의 개념과 사용법"
excerpt: BindAction in Unreal Engine 4

categories:
  - UE4
tags:
  - [바인드, BindAction, UE4, 언리얼]

toc: true
toc_sticky: true
 
date: 2023-10-23
last_modified_at: 2027-01-02 03:15:00 +0900
---

## BindAction 개요
---
BindAction은 게임에서 "특정 행동"과 "입력"을 연결해 주는 도구입니다. 마치 스위치와 전구의 관계와 같아요. 스위치를 누르면 (입력), 전구에 불이 들어오는 (행동) 것처럼, 특정 키를 누르거나 마우스 버튼을 클릭하면 (입력), 게임 속 캐릭터가 점프하거나 공격하는 등의 특정 행동 (행동)을 실행하도록 연결해 주는 것이 바로 BindAction입니다.<br>

예를 들어, "스페이스 바"를 누르면 "점프"하는 행동을 하도록 설정할 수 있습니다. 이때 "스페이스 바"는 입력, "점프"는 행동이 되는 것이죠. BindAction은 이 둘을 연결해 주는 역할을 합니다.
<br><br>

## 사용법: Action Mapping 설정

UE4의 Edit > Project Settings > Input에서 Action Mappings에 Jump를 추가한 뒤 Space Bar를 선택한다. Character의 SetupPlayerInputComponent에서 해당 이름을 함수에 연결한다. 기존 엔진의 ACharacter를 그대로 상속하며 사용자 정의 클래스 이름은 AMyCharacter처럼 구별해야 한다. Pressed는 키를 누를 때, Released는 뗄 때 실행될 이벤트다.

![UE4 입력 흐름 — Jump: Space Bar — Pressed: Jump() — Released: StopJumping()](/assets/images/editorial/ue4-bindaction-deep-dive.svg)

*UE4 입력 흐름 개념도 (설명용).*

## 3. 점프 버튼의 Pressed와 Released를 올바르게 연결하는 방법

ACharacter는 엔진의 기존 기반 클래스이므로 새 클래스 이름을 AMyCharacter로 지정한다. 아래 예시는 UE4.27의 기존 Action Mapping 방식이다. 프로젝트 Settings > Input에서 Jump를 Space Bar에 연결하고, Character를 기반으로 만든 클래스에 코드를 넣는다.

~~~cpp
// MyCharacter.h (기존 프로젝트 API 매크로 유지)
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "MyCharacter.generated.h"

UCLASS()
class AMyCharacter : public ACharacter
{
    GENERATED_BODY()
public:
    AMyCharacter();
protected:
    virtual void SetupPlayerInputComponent(
        UInputComponent* PlayerInputComponent) override;
};
~~~

~~~cpp
// MyCharacter.cpp
#include "MyCharacter.h"
#include "Components/InputComponent.h"

AMyCharacter::AMyCharacter()
{
    JumpMaxHoldTime = 0.2f;
}
void AMyCharacter::SetupPlayerInputComponent(
    UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    check(PlayerInputComponent);
    PlayerInputComponent->BindAction("Jump", IE_Pressed,
        this, &ACharacter::Jump);
    PlayerInputComponent->BindAction("Jump", IE_Released,
        this, &ACharacter::StopJumping);
}
~~~

JumpMaxHoldTime을 양수로 설정하면 버튼 누르는 시간에 따라 캐릭터의 점프 높이를 변화시키는 엔진 기능을 사용할 수 있다. Released에서 StopJumping을 호출하여 상태를 해제한다. 매 Tick마다 LaunchCharacter를 호출하면 프레임레이트에 따른 물리 효과 및 무한 상승 문제가 생길 수 있으므로 피한다.

## 4. 입력이 전달되지 않을 때 점검 순서

1. 레벨에서 해당 Pawn을 플레이어가 Possess하고 있는가?
2. 입력 매핑 이름 "Jump"가 실제 설정과 일치하는가?
3. SetupPlayerInputComponent가 호출되고 Super도 호출했는가?
4. UI 모드가 키보드 입력을 소비하거나 다른 InputComponent가 우선 처리하는가?
5. 버튼을 누르고 놓을 때 각각 한 번 트리거되는가?

Action Mapping은 버튼 이벤트에, Axis Mapping은 프레임에 걸쳐 연속적인 입력 값을 처리하는 데 적합하다. UE5의 Enhanced Input은 Input Action 및 Mapping Context 기반의 별도 API이므로 이 UE4 코드를 그대로 적용하지 않는다. [Epic UE4.27 Input](https://dev.epicgames.com/documentation/en-us/unreal-engine/input?application_version=4.27)

<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
