---
title:  "[Unity] Admob Unsupported class version number 에러 대응"
excerpt: AdMob Android 빌드의 Java 클래스 버전과 Gradle 호환성 오류 진단

categories:
  - Unity Error Respond
tags:
  - [Unity, 유니티, Admob, 에러 대응]

toc: true
toc_sticky: true
 
date: 2024-03-21
last_modified_at: 2027-01-02 04:10:00 +0900
---

![클래스 파일 버전을 읽고 어떤 도구가 해석 실패하는지 분리한다.](/assets/images/editorial/error-respond-admob-unsupported-class-deep-dive.svg)

*클래스 파일 버전을 읽고 어떤 도구가 해석 실패하는지 분리한다.*

## 왜 오류가 발생하는가?

Unity의 AdMob Android 빌드에서 Unsupported class file major version 오류가 발생하면 JVM 자체 또는 Gradle의 Groovy/ASM, AGP·D8/R8 등의 바이트코드 처리기가 해당 클래스 형식을 읽을 수 없는 경우가 있다. SDK 설치 여부와 Java class file 버전은 별도 축이다.

| class major | Java |
|---|---|
| 52 | 8 |
| 55 | 11 |
| 61 | 17 |
| 65 | 21 |

예를 들어 major 61은 Java 17 형식이다. 오래된 Gradle이 Java 17 클래스 파일을 읽지 못하는 경우 JDK만 올리는 것으로 해결되지 않는다. 반대로 AGP 8 계열은 실행 JDK 17 이상이 필요한 조합이 있으므로 JDK를 무작정 낮추면 빌드가 실패한다.

## 진단 절차

1. Unity Console과 Editor.log에서 최초 오류와 stack trace를 확인한다. UnsupportedClassVersionError가 JVM에서 발생했는지, Gradle buildscript 처리 중 발생했는지 구분한다.
2. Unity External Tools의 실제 JDK 경로와 exported Gradle 프로젝트의 wrapper, AGP 버전을 기록한다. 터미널의 java가 Unity가 사용하는 JVM과 반드시 같은 것은 아니다.
3. 내보낸 Android 프로젝트에서는 Windows에서 gradlew.bat --version, macOS/Linux에서 ./gradlew --version으로 실제 실행 JVM과 Gradle 버전을 본다. 의존 모듈 확인은 :launcher:dependencies를 사용한다.
4. 설치된 Unity 릴리스와 Mobile Ads plugin의 공식 지원 조합을 확인한다. Unity 버전이 오래되면 Google의 공식 Android export 절차 또는 Unity 업데이트가 더 적절할 수 있다.
5. 변경 전 프로젝트를 커밋하고 한 조합씩 바꾼다. Gradle daemon을 --stop으로 종료하고 다시 빌드한 뒤 동일 에러의 제거와 APK/AAB 생성까지 검증한다.

## 클래스 버전을 독립적으로 확인하는 코드

아래 예제는 클래스 파일 헤더의 major 값을 읽는다. 실제 클래스는 javap -verbose로도 확인할 수 있다.

~~~python
import struct
def java_major(header):
    if len(header)<8 or header[:4]!=b'\xca\xfe\xba\xbe':
        raise ValueError("not a class header")
    _,major=struct.unpack(">HH",header[4:8])
    return major
assert java_major(bytes.fromhex("cafebabe0000003d"))==61
~~~

주의할 점: 캐시 전체 삭제, R8 규칙에서 모든 Google 클래스를 보존, API target을 임의로 31에 고정하는 것은 이 오류의 일반적인 해결책이 아니다. 캐시 손상이 입증되면 해당 프로젝트 캐시만 새로 생성하고, minSdk/targetSdk/compileSdk는 광고 SDK와 Android 배포 요구사항을 각각 확인한다.

- [Google AdMob Unity Android 빌드 가이드](https://developers.google.com/admob/unity/android)
- [Android 빌드의 JDK](https://developer.android.com/build/jdks)
- [Unity Gradle 매뉴얼](https://docs.unity3d.com/Manual/android-gradle-overview.html)
