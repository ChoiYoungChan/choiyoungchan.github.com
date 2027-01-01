---
title:  "[Unity] 유니티 Tenjin SDK 중복 빌드 에러 대응하기"
excerpt: fix duplicate-tenjinSDK build error

categories:
  - Unity Error Respond
tags:
  - [Unity, duplicate, build error, 유니티, 중복 에러, 빌드 에러, build error]

toc: true
toc_sticky: true
 
date: 2022-08-10
last_modified_at: 2027-01-02
---

## 원인
---

Tenjin SDK 중복 빌드 에러는 주로 다음과 같은 원인으로 발생합니다.

1. 두 개 이상의 Tenjin SDK 임포트: 마치 같은 발표 자료를 두 개 이상 복사해둔 것과 같습니다. 유니티 프로젝트에 Tenjin SDK가 여러 개 임포트되어 있는 경우, 빌드 과정에서 클래스나 리소스가 중복되어 충돌이 발생합니다. <br>예를 들어, Asset Store에서 받은 SDK와 별도로 직접 파일을 추가한 경우, 또는 다른 플러그인에 Tenjin SDK가 포함된 경우 발생할 수 있습니다.<br>

2. Plugin 폴더 내 중복 파일: 유니티의 Plugins 폴더는 플랫폼별 플러그인을 관리하는 곳입니다. 이 폴더 안에 Tenjin 관련 파일이 중복되어 있는 경우에도 에러가 발생할 수 있습니다. <br>특히, Android, iOS 등 플랫폼별 폴더 내에 중복된 .aar, .jar, .framework 파일이 있는지 확인해야 합니다. 마치 발표 자료의 최종본과 수정본이 같은 폴더에 섞여 있는 상황과 같습니다.<br>

3. 다른 플러그인과의 충돌: 다른 플러그인에서도 Tenjin SDK의 일부 또는 유사한 라이브러리를 사용하는 경우 충돌이 발생할 수 있습니다. 다른 조의 발표 자료에 우리 조의 자료 일부가 무단으로 포함된 상황과 같습니다. <br>예를 들어, Firebase나 Adjust와 같은 광고 측정 SDK와 충돌이 발생할 수 있습니다.<br>

4. 잘못된 SDK 버전 또는 설치: Tenjin SDK의 버전이 프로젝트의 다른 플러그인이나 유니티 버전과 호환되지 않는 경우, 또는 SDK 설치 과정에서 오류가 발생한 경우에도 문제가 발생할 수 있습니다. 마치 오래된 참고 자료를 최신 발표에 사용하거나, 자료가 손상된 경우와 같습니다.<br>

5. Gradle 설정 충돌 (Android): Android 빌드 시 Gradle 설정 파일 (build.gradle, settings.gradle)에서 Tenjin 관련 설정이 중복되거나 충돌하는 경우 에러가 발생할 수 있습니다. <br>마치 발표 자료의 목차나 참고 문헌 목록이 두 가지 버전으로 작성되어 충돌하는 상황과 같습니다.

<br>

## 해결 방법
---
이제 이러한 문제들을 어떻게 해결할 수 있는지 살펴보겠습니다.

1. Tenjin SDK 단일 임포트 확인: 프로젝트 내에 Tenjin SDK가 단 하나만 임포트되어 있는지 확인합니다. 불필요한 SDK는 삭제합니다. 발표 자료를 하나로 통합하는 과정과 같습니다.
    * Assets 폴더에서 "Tenjin" 또는 "TenjinSDK"를 검색하여 중복된 폴더나 파일을 확인합니다.
    * 중복 공급 경로를 확인한 뒤 버전 관리에서 하나만 제거합니다.

2. Plugins 폴더 정리: Plugins 폴더 및 하위 폴더 (Android, iOS 등)를 확인하여 Tenjin 관련 파일이 중복되어 있는지 확인합니다. 중복된 파일이 있다면 삭제합니다. 마치 최종 발표 자료만 남기고 나머지 초안들을 모두 정리하는 것과 같습니다.
    * 특히, Android 폴더 내의 .aar 파일과 iOS 폴더 내의 .framework 파일의 중복 여부를 꼼꼼히 확인해야 합니다.

3. 플러그인 충돌 확인 및 해결: 다른 플러그인과의 충돌이 의심되는 경우, 해당 플러그인의 문서 또는 개발자에게 문의하여 충돌 여부를 확인하고 해결 방법을 찾아야 합니다. 마치 다른 조와 협의하여 자료의 중복 부분을 조정하는 과정과 같습니다.
    * 가능하다면, 충돌하는 플러그인의 버전을 업데이트하거나, 다른 대안을 찾아보는 것이 좋습니다.

4. 최신 버전 SDK 사용 및 재설치: Tenjin SDK의 최신 버전을 사용하고 있는지 확인하고, 문제가 지속될 경우 SDK를 다시 설치해봅니다. 마치 최신 참고 자료를 사용하고, 자료가 손상되었을 경우 다시 다운로드 받는 것과 같습니다.
    * Tenjin 공식 웹사이트 또는 Asset Store에서 최신 버전의 SDK를 다운로드 받을 수 있습니다.
    * 호환 버전과 기존 설정 백업을 확인하고 한 가지 설치 경로를 유지합니다.

5. Gradle 설정 확인 및 수정 (Android): Android 빌드 시 발생하는 에러라면, Gradle 설정 파일을 확인하여 Tenjin 관련 설정이 중복되거나 충돌하는 부분을 수정해야 합니다. 마치 발표 자료의 목차나 참고 문헌 목록을 하나의 버전으로 통일하는 과정과 같습니다.
    * build.gradle 파일의 dependencies 블록에서 Tenjin 라이브러리가 한 번만 선언되어 있는지 확인합니다.
    * settings.gradle 파일에서 Tenjin 모듈이 올바르게 포함되어 있는지 확인합니다.

<br> 

[Top](#){: .btn .btn--primary }{: .align-right}

## Duplicate class 원인을 산출물에서 찾는 절차

![Duplicate class 원인을 산출물에서 찾는 절차](/assets/images/editorial/error-respond-duplicate-tenjinSDK-deep-dive.svg)

오류 로그가 Duplicate class com.example.SomeClass found in modules A and B 형태라면 클래스가 어느 두 아티팩트에 포함되는지가 핵심입니다. 파일명이 비슷하다는 이유만으로 삭제하지 마세요. 아래 절차는 Android Gradle 프로젝트를 export한 경우의 예입니다. 모듈·configuration 이름은 Unity/AGP 버전에 따라 다릅니다.

~~~bash
# Export Android Gradle project; from its root (Linux/macOS)
./gradlew :unityLibrary:dependencies --configuration releaseRuntimeClasspath
./gradlew :unityLibrary:dependencyInsight --configuration releaseRuntimeClasspath --dependency tenjin
./gradlew :launcher:dependencies --configuration releaseRuntimeClasspath
# Windows: gradlew.bat instead of ./gradlew
~~~

1. Console 첫 오류에서 중복 클래스의 완전한 이름과 두 모듈을 복사합니다.
2. Assets/Plugins/Android의 로컬 AAR/JAR와 Packages/manifest.json, Packages/packages-lock.json에서 SDK 설치 경로를 확인합니다.
3. External Dependency Manager가 관리하는 Dependencies XML과 resolver 결과에서 같은 라이브러리를 중복 공급하는지 확인합니다. dependencyInsight는 Maven 의존성 경로를 보여주지만 로컬 패키지 내부에 포함된 클래스는 별도 확인이 필요합니다.
4. AAR는 ZIP 구조이므로 사본을 열어 classes.jar 내부 목록을 검사합니다. jar tf classes.jar에서 오류 클래스 경로가 두 아티팩트에 모두 존재하는지 확인합니다.
5. 버전 관리 브랜치에서 중복 공급 경로 하나를 제거하거나 SDK가 지원하는 정상 설치 경로로 교체하고 resolver를 다시 실행합니다. iOS duplicate symbol은 Xcode Link Binary With Libraries, CocoaPods 설치 및 프레임워크 중복을 확인합니다.

예상 결과는 같은 클래스가 해당 플랫폼 런타임 클래스패스에 한 번만 남고 release 빌드가 성공하는 것입니다. SDK 초기화, 이벤트 전송, 테스트 기기 동작도 검증합니다. 단순 packagingOptions exclude로 클래스 충돌을 덮지 마세요. [Tenjin Unity SDK](https://github.com/tenjin/tenjin-unity-sdk), [Gradle 의존성 디버깅](https://docs.gradle.org/current/userguide/viewing_debugging_dependencies.html). 실제 SDK 프로젝트가 없어 여기서는 빌드를 실행하지 않았습니다.


[Top](#){: .btn .btn--primary }{: .align-right}
