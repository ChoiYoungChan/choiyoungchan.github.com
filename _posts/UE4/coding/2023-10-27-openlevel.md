---
title:  "[UE4] 언리얼 엔진의 OpenLevel의 개념과 사용법"
excerpt: OpenLevel in Unreal Engine

categories:
  - UE4
tags:
  - [OpenLevel, UE4, 언리얼]

toc: true
toc_sticky: true
 
date: 2023-10-23
last_modified_at: 2027-01-01
---

## OpenLevel의 개념

Unreal Engine의 OpenLevel은 다른 맵으로 이동하는 GameplayStatics 함수입니다. 타이틀 화면에서 실제 플레이 맵으로 전환하거나 게임에서 다음 스테이지로 이동할 때 사용할 수 있습니다. 일반적인 맵 전환에서는 기존 World의 액터가 정리되고 새 World와 그 안의 액터가 생성되므로 기존 액터 포인터가 계속 유효하다고 가정하면 안 됩니다.

![현재 레벨에서 새 맵으로 전환하는 흐름](/assets/images/editorial/ue4-open-level.svg)

## Blueprint에서 사용

1. 위젯 버튼 OnClicked 또는 트리거 이벤트에 Open Level 노드를 연결합니다.
2. Level Name에 프로젝트 내 맵 이름을 넣습니다.
3. Absolute와 Options는 이동 URL의 옵션을 다루는 입력입니다.

`Absolute=true`는 기존 이동 옵션을 리셋함을 뜻하며 seamless travel 설정이 아닙니다. 

## C++ 코드 예제

```cpp
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"

// AActor 등의 멤버 함수 내부에서 호출합니다.
void AMyActor::GoToStage()
{
    if (GetWorld() == nullptr)
        return;

    UGameplayStatics::OpenLevel(
        this, FName(TEXT("/Game/Maps/Stage01")),
        true, FString(TEXT("Difficulty=Normal")));
}
```

AMyActor 클래스에 GoToStage를 선언하고 실제 프로젝트에 /Game/Maps/Stage01 맵이 있어야 합니다. 게임 패키징에 맵이 포함되는지도 확인해야 에디터뿐 아니라 빌드된 실행 파일에서 전환됩니다. 새 GameMode에서 이동 옵션을 읽을 수 있지만 신뢰가 필요한 multiplayer 설정은 서버에서 검증해야 합니다.

## OpenLevel, Streaming, Seamless Travel 비교

| 방법 | 특징 | 대표 사용 |
| --- | --- | --- |
| OpenLevel | 다른 맵을 엶 | 메뉴 → 게임 |
| Level Streaming | 현재 World에서 서브레벨을 로드·언로드 | 넓은 지역 나누기 |
| Seamless Travel | 네트워크 연결 유지 등을 위한 전환 흐름 | 서버 맵 교체 |

Seamless Travel은 GameMode의 bUseSeamlessTravel 및 transition map 설정, 서버의 travel 경로 등이 관련됩니다. OpenLevel의 세 번째 인자를 true로 설정한다고 페이드가 자동으로 생기거나 캐릭터 위치가 자동 보존되지 않습니다. 싱글플레이에서 맵을 넘나드는 데이터를 유지하려면 GameInstance 또는 SaveGame과 같은 저장 설계를 검토합니다.

검증할 때는 존재하지 않는 맵, 패키징 누락, 맵 전환 후 객체 상태, 반복 호출, 네트워크 연결 조건을 비교합니다.

참고: [UE4.27 GameplayStatics](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GameplayStatics?application_version=4.27), [Epic OpenLevel API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/Kismet/UGameplayStatics/OpenLevel?application_version=5.5).

[Top](#){: .btn .btn--primary }{: .align-right}
