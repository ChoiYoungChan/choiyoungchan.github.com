---
title:  "[Unity] 유니티 모바일 애플리케이션 최적화 완벽 가이드: 쾌적한 모바일 경험을 위한 모든 것"
excerpt: Unity Mobile Optimization

categories:
  - Unity
tags:
  - [Unity, Mobile Optimization, 모바일 애플리케이션 최적화, 유니티]

toc: true
toc_sticky: true
 
date: 2024-06-20
last_modified_at: 2027-01-02 04:40:00 +0900
---

# 유니티 모바일 애플리케이션 최적화 완벽 가이드: 쾌적한 모바일 경험을 위한 모든 것

유니티로 개발된 모바일 애플리케이션은 다양한 플랫폼에서 실행될 수 있지만, 모바일 환경의 제약으로 인해 성능 최적화가 필수적입니다. 이 글에서는 유니티 모바일 애플리케이션의 성능을 최적화하는 다양한 방법을 단계별로 자세히 설명합니다.

## 1. 최적화의 중요성

모바일 기기는 PC나 콘솔보다 성능이 제한적이므로 최적화가 중요합니다. 최적화를 통해 다음과 같은 이점을 얻을 수 있습니다.

* **향상된 성능**: 부드러운 프레임 속도와 빠른 로딩 시간으로 사용자 경험 향상
* **배터리 수명 연장**: 자원 사용량 감소로 배터리 소모량 감소
* **기기 호환성 향상**: 저사양 기기에서도 원활한 실행 가능

## 2. 최적화 단계

### 2.1. 프로젝트 설정 최적화

* **타겟 플랫폼 설정**: `Edit > Project Settings > Player`에서 타겟 플랫폼을 정확하게 설정합니다.
* **그래픽스 API 설정**: `Player > Other Settings`의 Graphics APIs 항목에서 모바일 기기에 적합한 그래픽스 API(Vulkan, OpenGL ES 등)를 선택합니다.
* **해상도 및 품질 설정**: `Edit > Project Settings > Quality`에서 모바일 기기에 맞는 해상도와 품질 설정을 선택합니다.
* **스크립트 백엔드 설정**: `Edit > Project Settings > Player > Other Settings`에서 `Scripting Backend`에서 배포 플랫폼에 맞는 선택을 하고 실제 기기에서 IL2CPP 빌드를 측정합니다.

### 2.2. 그래픽스 최적화

* **텍스처 최적화**: 텍스처 압축, 밉맵 생성, 텍스처 크기 축소 등을 통해 메모리 사용량을 줄입니다.
* **메시 최적화**: 폴리곤 수 감소, 메시 압축, LOD(Level of Detail) 적용 등을 통해 렌더링 부하를 줄입니다.
* **셰이더 최적화**: 복잡한 셰이더 사용을 최소화하고, 모바일 기기에 적합한 셰이더를 사용합니다.
* **라이트 최적화**: 실시간 라이트 사용을 최소화하고, 베이크된 라이트를 사용합니다.
* **파티클 시스템 최적화**: 파티클 수 감소, 파티클 크기 축소, 파티클 셰이더 최적화 등을 통해 렌더링 부하를 줄입니다.
* **UI 최적화**: UI 요소 수를 최소화하고, UI 캔버스 설정을 최적화합니다.

### 2.3. 스크립트 최적화

* **불필요한 연산 제거**: 반복문 최적화, 불필요한 함수 호출 제거 등을 통해 CPU 부하를 줄입니다.
* **객체 풀링(Object Pooling) 사용**: 자주 생성 및 삭제되는 객체를 풀링하여 메모리 할당 및 해제 비용을 줄입니다.
* **코루틴(Coroutine) 활용**: 긴 연산을 프레임별로 분할할 수 있지만 코루틴 자체가 별도 스레드를 만들지는 않습니다.
* **데이터 구조 최적화**: 적절한 데이터 구조(딕셔너리, 집합 등)를 사용하여 검색 및 접근 속도를 향상시킵니다.
* **가비지 컬렉션(Garbage Collection) 최적화**: 불필요한 객체 생성을 줄여 가비지 컬렉션 빈도를 줄입니다.

### 2.4. 물리 엔진 최적화

* **충돌 검사 최적화**: 불필요한 충돌 검사를 줄이고, 충돌 레이어 설정을 최적화합니다.
* **물리 연산 최적화**: 물리 연산 횟수를 줄이고, 물리 재질 설정을 최적화합니다.

### 2.5. 빌드 설정 최적화

* **빌드 크기 최적화**: 사용하지 않는 에셋 제거, 에셋 번들 사용 등을 통해 빌드 크기를 줄입니다.
* **비동기 에셋 로딩**: Addressables 등의 실제 비동기 로딩 API를 사용하여 초기 로딩 시간을 줄입니다.
* **빌드 압축 설정**: 빌드 압축 설정을 통해 빌드 크기를 줄입니다.

### 2.6. 프로파일링 도구 활용

* **유니티 프로파일러**: CPU, GPU, 메모리 사용량 등을 분석하여 성능 병목 지점을 파악합니다.
* **모바일 기기 프로파일러**: 실제 모바일 기기에서 성능을 측정하고 분석합니다.
* **Xcode Instruments (iOS)**: iOS 기기에서 성능을 측정하고 분석합니다.
* **Android Studio Profiler (Android)**: Android 기기에서 성능을 측정하고 분석합니다.
<br><br>

![목표 프레임 시간에서 CPU/GPU 병목을 구분하고 실제 기기에서 확인한다.](/assets/images/editorial/unity-mobile-optimaization-deep-dive.svg)

*목표 프레임 시간에서 CPU/GPU 병목을 구분하고 실제 기기에서 확인한다.*

## 실측 기반으로 60fps와 30fps 목표를 잡기

60fps의 프레임 예산은 16.67ms, 30fps는 33.33ms다. CPU와 GPU가 파이프라인에서 겹쳐 실행되므로 단순한 합산보다는 Profiler Timeline, GPU 모듈과 Frame Debugger를 확인한다. GPU 제한이라면 해상도와 overdraw, shader를 줄이는 것이 CPU 스크립트 수정보다 효과적일 수 있다.

~~~csharp
using UnityEngine;
public class MobileFramePolicy : MonoBehaviour
{
    [SerializeField] private int targetFps = 30;
    void Awake()
    {
        Application.targetFrameRate = targetFps;
    }
}
~~~

모바일의 화면 갱신률과 목표값의 관계는 지원되는 기기에 따라 다르며 실제 프레임이 목표값으로 보장되지는 않는다. 평균 FPS만 보지 말고 프레임 시간 p95/p99와 발열 전후 성능을 기록한다. 10분 실행해서 thermal throttling이 발생하는지 확인하는 것이 10초 에디터 측정보다 실용적이다.

RGBA32 2048×2048 텍스처는 밉맵 제외 16MiB, ASTC 6×6이라면 ceil(2048/6)²×16byte ≈1.78MiB다. 전체 밉 체인은 약 1/3의 추가 메모리가 필요하다. ASTC 지원이 없는 기기는 해당 포맷 fallback과 비교한다. StreamingAssets 폴더의 파일은 자동 비동기 로딩되지 않으니 플랫폼별 읽기 방법도 확인한다.

- [Unity Profiler](https://docs.unity3d.com/Manual/Profiler.html)
- [Unity Application.targetFrameRate](https://docs.unity3d.com/ScriptReference/Application-targetFrameRate.html)


[Top](#){: .btn .btn--primary }{: .align-right}
