---
title:  "[Unity] 유니티에서 Obb파일 빌드하는 방법"
excerpt: build Obb file at Unity

categories:
  - Unity
tags:
  - [Unity, Obb]

toc: true
toc_sticky: true
 
date: 2022-08-13
last_modified_at: 2027-01-01
---

## APK + OBB 방식이란?

기존 Android 게임에서 앱 설치 파일에 모든 리소스를 포함하기 어렵다면 APK와 확장 파일 OBB를 분리해서 배포할 수 있었습니다. APK는 실행 코드 등을 포함하고 OBB에는 큰 텍스처나 음원처럼 별도 관리할 데이터를 넣습니다. 이 글의 화면은 2022년 Unity의 레거시 APK 빌드 설정입니다.

**신규 Google Play 앱을 배포하는 경우에는 AAB(Android App Bundle)와 Play Asset Delivery를 우선 검토해야 합니다.** Google Play는 2021년 8월부터 신규 앱에 AAB를 요구하며 AAB는 OBB 확장 파일을 지원하지 않습니다. 과거 APK 기준 크기 제한을 현재 AAB 한도로 간주하면 안 됩니다.

## 기존 Unity 프로젝트에서 APK + OBB 분리 빌드

1. Android 플랫폼으로 전환하고 Player Settings를 엽니다.
2. Publishing Settings 또는 해당 Unity 버전의 Android 분할 빌드 항목을 찾습니다.

![레거시 Unity Player Settings 화면](https://user-images.githubusercontent.com/40765022/184476664-c7f6b801-c3c8-4e71-a6d9-8a51ccac012d.png)

![Android Publishing Settings 예시](https://user-images.githubusercontent.com/40765022/184476665-6247457a-f5ac-43fe-aef3-f35eeacedb68.png)

3. APK 빌드 모드에서 Split Application Binary를 선택합니다.

![Split Application Binary를 켜는 설정](https://user-images.githubusercontent.com/40765022/184476666-a8fa723a-450e-4447-8d11-bc4b9703510a.png)

4. 빌드를 실행하고 APK와 OBB가 실제로 생성되었는지 확인합니다. Unity 버전과 배포 형태에 따라 해당 옵션의 표시 여부와 이름이 달라질 수 있습니다.

## 신규 앱의 리소스 배포 설계

| 방식 | 무엇을 제공하는가? | 적합한 상황 |
|---|---|---|
| APK + OBB | 실행 파일과 확장 리소스 | 과거 APK 기반 배포 유지 |
| AAB + install-time | 설치와 함께 필요한 에셋 | 첫 실행에 필수인 리소스 |
| AAB + fast-follow | 설치 완료 후 다운로드 | 첫 화면 이후 필요한 에셋 |
| AAB + on-demand | 요청할 때 받는 에셋 | 선택형 스테이지나 대형 패키지 |

900MB 규모의 가상 게임을 예로 들면, 실행부와 첫 스테이지 150MB, 후속 스테이지 500MB, 선택형 고화질 텍스처 250MB처럼 사용자 경험에 맞춰 나눌 수 있습니다. 실제 전송 용량은 압축 방법과 기기별 APK 생성 방식에 따라 달라집니다.

## 테스트 시 주의사항

APK만 단독 설치하거나 OBB 이름과 버전이 맞지 않으면 리소스를 찾을 수 없을 수 있습니다. AAB 방식에서도 다운로드 진행, 중단 후 재시도, 부족한 저장 공간, 오프라인 실행을 실제 기기에서 확인합니다. 스토어 정책 및 Unity 버전에 맞는 배포 방법을 선택하고 임의의 외부 OBB 다운로드에 의존하지 않는 것이 좋습니다.

공식 문서: [APK 확장 파일](https://developer.android.com/google/play/expansion-files), [Android App Bundle](https://developer.android.com/guide/app-bundle), [Play Asset Delivery](https://developer.android.com/guide/playcore/asset-delivery).

[Top](#){: .btn .btn--primary }{: .align-right}
