---
title:  "[Unity] APK또는 Keystore파일에서 fingerprint찾는법"
excerpt: Android APK 및 Keystore 서명 인증서 SHA-1·SHA-256 확인

categories:
  - Unity
tags:
  - [Unity, fingerprint, APK, Keystore,유니티]

toc: true
toc_sticky: true
 
date: 2025-01-12
last_modified_at: 2027-01-01
---

## 인증서 Fingerprint란 무엇인가?

APK 서명 인증서의 SHA-1 또는 SHA-256 지문은 인증서 바이트를 해시한 값입니다. Firebase, OAuth 등에서 패키지 이름과 함께 앱을 식별하는 데 사용됩니다. 암호나 개인 키와 다르지만 실제 개인 키 파일은 공개하거나 공유하지 않아야 합니다. Google Play App Signing을 사용한다면 로컬 업로드 키와 스토어가 배포 APK에 사용하는 앱 서명 키가 달라질 수 있습니다.

![빌드 서명과 Google Play 배포 서명 관계](/assets/images/editorial/android-fingerprint.svg)

## Keystore에서 확인하기

JDK가 설치되어 있고 keytool 경로가 등록되어 있는 환경에서 실행합니다.

```bash
keytool -list -v -keystore my-upload-key.keystore -alias my-key-alias
```

비밀번호는 프롬프트에서 입력합니다. 출력에서 SHA1과 SHA256을 확인합니다. SHA-1은 20바이트(40자리 16진수), SHA-256은 32바이트(64자리 16진수)이며 보통 콜론으로 구분되어 보입니다. 임의의 짧은 예시 값을 실제 지문으로 제출하지 마십시오.

## APK에서 실제 서명 확인하기

Android SDK Build Tools의 apksigner를 이용합니다.

```bash
apksigner verify --verbose --print-certs app-release.apk
```

서명 검증에 성공하면 signer 인증서 관련 SHA-256/SHA-1 digest가 나타납니다. 여러 signer가 있다면 각각 확인합니다. 예전 `keytool -printcert -jarfile app-release.apk` 방식은 JAR 서명(v1)에 의존할 수 있으므로 v2/v3 등으로 서명된 APK에서는 apksigner를 사용합니다.

## 서비스 연동에서 무엇을 등록해야 하나?

| 설치한 앱 | 확인할 인증서 |
| --- | --- |
| 로컬 디버그 빌드 | debug keystore |
| 자체 서명한 로컬 릴리즈 APK | 해당 릴리즈 keystore |
| Google Play 출시 앱 | Play Console의 앱 서명 인증서 |

예를 들어 로컬 빌드에서 Google 로그인이 되지만 스토어 배포본에서 실패한다면, 실제 배포본의 package name과 앱 서명 SHA 지문이 연동 서비스에 등록되었는지부터 확인합니다. 해시 값을 추측하거나 서로 다른 앱 지문을 복사하지 않습니다.

공식 문서: [Android 앱 서명](https://developer.android.com/studio/publish/app-signing), [apksigner](https://developer.android.com/tools/apksigner).

[Top](#){: .btn .btn--primary }{: .align-right}
