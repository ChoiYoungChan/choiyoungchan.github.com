---
title:  "[Unity] 유니티 Gradle Error 발생 대응 총정리"
excerpt: Responding to Gradle error

categories:
  - Unity Error Respond
tags:
  - [Unity, 유니티, Gradle, 그래들]

toc: true
toc_sticky: true
 
date: 2025-01-12
last_modified_at: 2027-01-02 04:40:00 +0900
---

## 유니티 빌드시 Gradle Error가 발생하는 원인과 해결 방법
---
* ***Gradle 버전 불일치***
  * 원인 : 프로젝트에서 사용하는 Gradle 버전과 유니티에서 사용하는 버전이 달라서 발생합니다.
  * 해결 방법
    * ```Edit > Preferences > External Tools > Gradle Installed with Unity```체크 해제 후 수동으로 Gradle 버전 설정
    * ```gradle-wrapper.properties에서 Gradle```버전 확인 후 맞춰줌
    * Unity가 요구하는 Gradle 버전을 공식 문서에서 확인하고 다운로드
<br><br>

* Gradle 캐시 문제
  * 원인 : Gradle 빌드 캐시가 손상되거나 오래된 파일이 남아 충돌하는것이 원인인 경우 입니다.
  * 해결 방법
    * 캐시 오류가 확인된 경우에만 해당 프로젝트 캐시를 재생성; 전체 사용자 캐시는 우선 보존
    * ```android\build```폴더 삭제 후 다시 빌드
    * 맞는 Unity 버전의 기본 External Tools 설정을 확인
<br><br>

* Android SDK / NDK / JDK 버전 문제
  * 원인 : 유니티 프로젝트에서 사용하는 Android SDK, NDK, JDK 버전이 일치하지 않아 발생하는 경우 입니다.
  * 해결 방법
    * ```Edit > Preferences > External Tools```에서 Unity가 제공하는 SDK, NDK, JDK를 사용
    * ```Project Settings > Player > Android```에서 정확한 버전 확인
    * ```gradle.properties```에서 ```org.gradle.java.home```경로 수정
<br><br>

* Proguard / R8 관련 오류
  * 원인 : Proguard 또는 R8이 잘못된 설정으로 인해 빌드 실패할 수도 있습니다.
  * 해결 방법
    * ```Assets/Plugins/Android/proguard-user.txt```에서 잘못된 규칙 수정
    * 오류 로그의 missing class 또는 규칙 문제를 확인; 구형 android.enableR8 설정을 추가하지 않음
    * Minify 비활성화는 원인 분리용 임시 시험으로만 사용할 수 있으며 출시 설정을 무조건 변경하지 않음
<br><br>

* Internet / Network 문제
  * 원인 : 흔하지는 않지만 Gradle이 의존성을 다운로드할 때 네트워크 문제 발생하는 경우 입니다.
  * 해결 방법
    * 네트워크 오류는 daemon 자체와 별개의 문제이며 최초 다운로드 오류를 확인
    * DNS, 프록시, TLS 오류 및 저장소 주소를 확인
    * wrapper와 Android Gradle Plugin 호환성 표를 확인한 뒤 명시적으로 변경
<br><br>

* Java Heap Space 오류
  * 원인 : Gradle 빌드 시 할당된 메모리 부족해서 발생하는 경우 입니다.
  * 해결 방법
    * ```gradle.properties```에 아래 추가
        ```
        org.gradle.jvmargs=-Xmx4096M
        ```
    * Unity Editor의 메모리 사용을 줄이거나 다른 프로그램 종료 후 빌드
<br><br>

* Unity Gradle Template 오류
  * 원인 : ```mainTemplate.gradle```이 손상되거나 누락되어 발생하는 경우입니다. 의외로 많이 발생합니다.
  * 해결 방법
    * mainTemplate.gradle을 버전 관리로 보존한 후 Unity 기본 템플릿과 diff
    * ```Edit > Preferences > External Tools```에서 ```Gradle Installed with Unity```체크 후 다시 빌드
<br><br>

* Keystore 관련 오류
  * 원인 : ```Keystore```파일이 누락되거나 암호가 달라서 발생하는 경우
  * 해결 방법
    * ```Player Settings > Publishing Settings에서 Keystore```경로 확인
    * 기존 배포 앱은 서명 키를 보존하고 Play App Signing의 키 관리 절차를 확인; 임의 교체 금지
<br><br>

* Firebase / Admob 플러그인 충돌
  * 원인 : Firebase나 Admob 같은 플러그인이 잘못 설정된 경우
  * 해결 방법
    * ```Assets/ExternalDependencyManager/Editor/Resolver```실행 후 ```Force Resolve```
    * dependency tree로 중복을 확인하고 어느 plugin이 사용하는지 파악한 뒤 하나씩 정리
<br><br>

* Unsupported class file major version 오류
  * 원인 : JVM 또는 Gradle 바이트코드 처리기의 지원 버전 불일치
  * 해결 방법
    * Unity·AGP·Gradle 공식 지원 조합에 맞는 JDK 선택
    * gradle.properties에서 org.gradle.java.home 수정
<br><br>

## 해결 방법에 대하여 개인적인 팁
---
1. 유니티 콘솔에서 전체 에러 메시지 확인
   * ```Preferences > Console```에서 ***Full Stack Trace*** 옵션 활성화를 해줍니다.
   * 오류 메시지를 기반으로 필요한 수정 진행합니다.
<br><br>

2. ***Gradle*** 빌드 수동 실행 테스트
    ```
    cd 프로젝트경로/Android
    ./gradlew build --stacktrace
    ```
<br>

3. ***Gradle*** 리포지토리 수동 업데이트
    ```
    ./gradlew build --refresh-dependencies
    ```
<br>

![정확한 실패 태스크를 찾고 호환성 문제와 네트워크 오류를 분리한다.](/assets/images/editorial/error-respond-unity-gradle-error-deep-dive.svg)

*정확한 실패 태스크를 찾고 호환성 문제와 네트워크 오류를 분리한다.*

## 오류 이름별 조사 절차

| 최초 오류 | 확인할 항목 |
|---|---|
| Unsupported class file major version | JVM/Gradle/AGP 버전 조합 |
| Could not resolve | 저장소 URL, 의존 버전, 네트워크 |
| Duplicate class | 중복 AAR/JAR의 제공 모듈 |
| Manifest merger failed | 충돌하는 AndroidManifest 속성 |
| Execution failed for task :...:minify... | R8 규칙, 누락된 클래스 |
| Keystore was tampered | 올바른 키 파일·비밀번호·alias |

Unity에서 Export Project로 생성한 Android 프로젝트를 사용해 다음 명령을 실행한다. Windows에서는 gradlew.bat을 사용한다.

~~~bash
./gradlew --version
./gradlew :launcher:dependencies
./gradlew :launcher:assembleDebug --stacktrace
~~~

Gradle의 첫 번째 "Caused by"와 실패 태스크가 해결의 출발점이다. 캐시나 플러그인을 모두 삭제하면 재현성이 깨지고 더 많은 다운로드가 필요해질 수 있다. baseline을 커밋하고 한 번에 하나의 조합만 변경하며, 같은 오류가 제거되었는지 APK/AAB 빌드까지 확인한다. 서명 오류라면 debug build 성공과 release 서명 문제를 분리한다. Java heap을 늘릴 때도 실제 물리 메모리 예산과 로그상의 OutOfMemoryError를 확인한다.

- [Unity Android supported dependency versions](https://docs.unity3d.com/Manual/android-supported-dependency-versions.html)
- [Android JDK 가이드](https://developer.android.com/build/jdks)
- [Gradle Java compatibility](https://docs.gradle.org/current/userguide/compatibility.html)


[Top](#){: .btn .btn--primary }{: .align-right}
