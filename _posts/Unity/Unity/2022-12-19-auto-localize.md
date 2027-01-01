---
title:  "[Unity] 유니티 다국어 지원(Localize)"
excerpt: Auto Localize in Unity

categories:
  - Unity
tags:
  - [Unity, Localize, 로컬라이즈, 유니티]

toc: true
toc_sticky: true
 
date: 2022-12-19
last_modified_at: 2027-01-02
---

## 앱 이름 현지화와 게임 내부 번역을 구분하기

스마트폰의 홈 화면에 표시되는 Android 앱 이름은 Android 리소스와 Manifest의 label로 결정됩니다. Unity 씬 내부의 메뉴, 자막, 구매 UI는 별도의 게임 번역 데이터 또는 Unity Localization 패키지에서 관리하는 편이 적절합니다. 이 글은 Android 런처에 표시되는 앱 이름을 대상으로 합니다.

## Android 리소스 작성

지원되지 않는 언어에서 사용할 기본값이 반드시 필요합니다. Android 라이브러리 또는 Android 모듈의 res 폴더 안에 아래 파일을 구성합니다.

```text
res/
  values/strings.xml
  values-ko/strings.xml
  values-ja/strings.xml
  values-zh-rCN/strings.xml
  values-zh-rTW/strings.xml
```

기본 영어 파일:

```xml
<resources>
    <string name="app_name">Adventure Lab</string>
</resources>
```

한국어 파일:

```xml
<resources>
    <string name="app_name">모험 연구소</string>
</resources>
```

일본어 파일:

```xml
<resources>
    <string name="app_name">冒険研究所</string>
</resources>
```

Manifest의 application label은 같은 리소스 키를 가리켜야 합니다. 예를 들어 `android:label="@string/app_name"`과 같이 참조합니다. 런처 Activity 또는 Activity alias가 별도의 label을 갖는 경우 해당 설정도 확인합니다.

![레거시 Unity 프로젝트의 언어별 리소스 디렉터리 예시](https://user-images.githubusercontent.com/40765022/208286790-aa434025-0ac3-4d4a-9ee9-d49edf9f38e0.png)

![각 언어별 strings 파일 배치 화면](https://user-images.githubusercontent.com/40765022/208286764-2657dafd-6a92-4e93-b8ff-ee0d57d03c0b.png)

## Unity 빌드에서 적용

기존 버전에서는 Assets/Plugins/Android/res 구조를 사용한 예가 있었습니다.

![기존 프로젝트 Android 리소스 폴더 위치](https://user-images.githubusercontent.com/40765022/208286762-e693892c-f51b-43be-995f-2c0e7c3a9c44.png)

![레거시 리소스 디렉터리 구성](https://user-images.githubusercontent.com/40765022/208286763-3a7ad5bb-8b11-4cc2-a00b-abc0c61f2591.png)

최근 Android Gradle 빌드 구조에서는 Android Library/AAR 플러그인 또는 내보낸 Gradle 프로젝트의 모듈 res 폴더에 리소스를 포함하는 방법을 검토합니다. 예전 위치만 그대로 복사하면 빌드가 실패하거나 리소스가 포함되지 않을 수 있으므로 사용하는 Unity 버전 문서를 확인합니다. 병합된 manifest와 리소스를 확인하여 다른 플러그인과 키가 충돌하지 않는지도 검사합니다.

## 실제 기기 검수

한국어, 일본어, 영어, 지원하지 않는 언어에서 앱 이름이 예상한 값으로 표시되는지 확인합니다. 홈 화면 이름이 길면 줄임 처리될 수 있습니다. Google Play 스토어의 앱 제목과 설명 번역은 Play Console 별도 설정이며, iOS는 InfoPlist.strings 등 해당 플랫폼의 현지화 방식이 필요합니다.

참고: [Android 현지화](https://developer.android.com/guide/topics/resources/localization), [Unity Android Gradle 프로젝트 구조](https://docs.unity3d.com/kr/current/Manual/android-gradle-project-structure.html).

[Top](#){: .btn .btn--primary }{: .align-right}
