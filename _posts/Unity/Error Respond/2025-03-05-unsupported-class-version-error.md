---
title:  "[Unity] 빌드 에러 Unsupported class version number error 원인과 해결 방법"
excerpt: Unsupported class version number error

categories:
  - Unity Error Respond
tags:
  - [Unity, Android, JDK, Gradle, UnsupportedClassVersionError]

toc: true
toc_sticky: true
 
date: 2025-03-05
last_modified_at: 2027-01-02
---

## Unsupported class version number는 무엇을 뜻할까?

Unity Android 빌드에서 UnsupportedClassVersionError 또는 Unsupported class file major version 오류가 나오면 Java 클래스 파일의 바이트코드 버전을 현재 JVM이나 Gradle의 분석기가 지원하지 못하는 경우를 우선 확인합니다. 일반적인 Unity 프로젝트 무한 로딩 문제와 원인이 다릅니다.

![빌드 도구가 클래스 파일을 읽는 버전 호환 흐름](/assets/images/editorial/unity-java-class-version.svg)

## 클래스 파일의 major version

| Java SE | Class major |
|---|---:|
| 8 | 52 |
| 11 | 55 |
| 17 | 61 |
| 21 | 65 |

예를 들어 class file version 61.0인데 현재 런타임이 55.0까지만 인식한다면 Java 17로 컴파일된 클래스를 Java 11 환경이 읽으려는 상황입니다. 단, Gradle의 Groovy/ASM 분석기 오류도 비슷한 표현을 사용할 수 있으므로 스택 트레이스에 어떤 구성 요소가 문제인지 확인합니다.

## 1. 실제 빌드가 사용하는 버전 확인

~~~text
java -version
javac -version
./gradlew --version
~~~ 

Windows에서는 Export한 Gradle 프로젝트의 gradlew.bat --version을 사용합니다. Unity 내부의 Android 빌드에서는 Preferences/External Tools에서 실제 설정된 JDK 경로를 확인합니다. 터미널의 java -version만으로 Unity가 사용하는 JDK가 같은 것인지 단정하지 않습니다.

## 2. 클래스 파일 버전 검증

Java의 .class 헤더에는 CAFEBABE 매직값과 minor, major 버전이 저장되어 있습니다. 다음은 독립적인 헤더 확인 예시입니다.

~~~python
from struct import unpack
def version(data):
    if len(data)<8 or data[:4]!=b"\xca\xfe\xba\xbe":
        raise ValueError("not a class header")
    minor,major=unpack(">HH",data[4:8])
    return major,minor
assert version(bytes.fromhex("CAFEBABE0000003D"))==(61,0)
~~~

실제 라이브러리의 class 파일은 javap -verbose로도 확인할 수 있습니다. JAR의 경우 문제가 생긴 클래스를 식별하고 실제 컴파일된 버전을 비교합니다.

## 3. 근본 원인에 맞춰 수정

1. Unity 버전, 지정 JDK, Gradle wrapper 및 Android Gradle Plugin 버전을 기록합니다.
2. 사용하는 Unity 버전의 Android 개발 환경 안내와 Gradle Java 호환 매트릭스를 확인합니다.
3. 라이브러리가 요구하는 JDK와 빌드 도구가 지원하는 JDK의 교집합을 찾습니다.
4. 프로젝트를 새 버전에 맞추거나, 라이브러리 소스의 컴파일 대상 Java release를 내릴 수 있는지 검토합니다.

단순히 최신 시스템 Java를 설치하거나 Library를 삭제한다고 해결되지 않습니다. Gradle 자체의 실행 JDK와 Java 컴파일 대상 버전은 별개이며, Android 에셋·플러그인·AGP 호환 관계도 유지해야 합니다. 설정 변경 전후 같은 빌드 작업을 실행해 최초 오류가 제거됐는지, 출력 APK/AAB가 정상 생성됐는지 확인합니다.

[Java VM 클래스 파일 규격](https://docs.oracle.com/javase/specs/jvms/se22/html/jvms-4.html) · [Gradle Java 호환 매트릭스](https://docs.gradle.org/current/userguide/compatibility.html)

[Top](#){: .btn .btn--primary }{: .align-right}
