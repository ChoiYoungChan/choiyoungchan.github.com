---
title:  "[UE4] UPROPERTY & UFUNCTION Setting"
excerpt: UE4 UPROPERTY 및 UFUNCTION 설정

categories:
  - UE4
tags:
  - [NavMesh, UPROPERTY, UFUNCTION, UE4, 언리얼]

toc: true
toc_sticky: true
 
date: 2023-10-23
last_modified_at: 2027-01-02
---

## UPROPERTY와 UFUNCTION은 왜 필요한가

Unreal의 리플렉션 시스템에 C++ 멤버 정보가 전달되어 에디터, Blueprint, 직렬화 및 네트워크 복제와 연동됩니다. 모든 멤버를 Blueprint에 노출하면 내부 불변 조건을 깨뜨리기 쉽습니다. 에디터 편집 권한과 Blueprint의 읽기/쓰기 권한은 독립된 설정입니다.

![에디터와 Blueprint, C++ 노출 권한](/assets/images/editorial/ue-property-function.svg)

## 주요 지정자 비교 (UE4 계열)

| UPROPERTY 지정자 | 의미 |
|---|---|
| EditAnywhere | 기본값과 배치된 인스턴스에서 편집 |
| EditDefaultsOnly | 클래스 기본값에서만 편집 |
| EditInstanceOnly | 개별 인스턴스에서만 편집 |
| VisibleAnywhere | 디테일 패널에서 표시, 직접 편집 불가 |
| BlueprintReadOnly / BlueprintReadWrite | Blueprint에서 읽기 / 읽고 쓰기 |
| Transient | 일반 저장 직렬화 대상에서 제외 |
| Replicated / ReplicatedUsing | 복제 대상으로 지정 / 복제 알림 함수 지정 |

BlueprintCallable은 UFUNCTION 지정자입니다. VisibleAnywhere만으로 Blueprint 읽기 노드가 생기는 것은 아닙니다. Replicated는 Actor의 복제 활성화와 GetLifetimeReplicatedProps 등록도 필요합니다.

## 예제: 제한된 체력 변경 API

~~~cpp
// HealthActor.h
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HealthActor.generated.h"

UCLASS()
class AHealthActor : public AActor {
    GENERATED_BODY()
public:
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Health",
              meta=(ClampMin="1.0"))
    float MaxHealth = 100.f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Health")
    float Health = 100.f;

    UFUNCTION(BlueprintCallable, Category="Health")
    void Heal(float Amount) {
        Health = FMath::Clamp(Health + FMath::Max(0.f, Amount),
                              0.f, MaxHealth);
    }

    UFUNCTION(BlueprintPure, Category="Health")
    bool IsAlive() const { return Health > 0.f; }

protected:
    virtual void BeginPlay() override {
        Super::BeginPlay();
        Health = MaxHealth;
    }
};
~~~

프로젝트 Actor 클래스에 적용 후 Unreal Header Tool이 정상 실행되도록 빌드합니다. Blueprint에서 MaxHealth를 120으로 설정하고 BeginPlay 시 Health가 120인지, Heal에 음수 값을 주어도 감소하지 않는지 확인합니다. 이 예시는 엔진 프로젝트 안에서 검증해야 하는 코드이며 네트워크 복제를 구현한 예제는 아닙니다.

## 함수 지정자의 차이

BlueprintCallable은 실행 핀을 제공하며, BlueprintPure는 일반적으로 실행 핀이 없습니다. Pure 함수는 여러 번 평가될 수 있으므로 무거운 연산이나 상태 변경을 넣지 않습니다. Server/Client/NetMulticast는 RPC의 실행 위치를 지정하고 Reliable은 전송 신뢰성에 관한 옵션입니다. 사용 엔진 버전의 RPC 선언과 소유권 규칙을 따르고 모든 틱에서 Reliable RPC를 남발하지 않습니다.

[Unreal Engine 공식 Properties 안내](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-uproperties)

[Top](#){: .btn .btn--primary }{: .align-right}
