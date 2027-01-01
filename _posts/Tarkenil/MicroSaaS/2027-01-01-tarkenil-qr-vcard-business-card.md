---
title: "[Micro SaaS] vCard QR 명함 만들기: 행사 현장에서 연락처 교환 효율화"
excerpt: "vCard 형식과 필요한 연락처 필드, 스마트폰 연락처 저장 검증 및 Tarkenil QR 활용 방법을 소개합니다."
categories:
  - "Micro SaaS"
tags:
  - Tarkenil QR
  - vCard
  - QR 명함
  - 네트워킹
  - B2B
toc: true
toc_sticky: true
date: 2027-01-01 01:28:20 +0900
last_modified_at: 2027-01-02
permalink: /micro-saas/tarkenil-qr-vcard-business-card/
---

## 명함을 받았는데 연락처를 다시 입력해야 할까?

전시회나 고객 미팅에서 명함을 교환한 뒤 이름, 회사명, 이메일, 전화번호를 다시 입력하는 경우가 있다. vCard 형식은 연락처 정보를 구조화된 데이터로 표현하며 QR 코드에 담아 지원되는 스마트폰에서 연락처 추가에 활용할 수 있다.

코드 범위에 필요한 업무용 연락처만 포함하고 실제 공유를 원하지 않는 개인 주소나 번호는 넣지 않는 것이 좋다.

## 1. vCard의 기본 구조

다음은 가상 사업 연락처를 위한 vCard 3.0 예제다.

```text
BEGIN:VCARD
VERSION:3.0
N:Kim;Alex;;;
FN:Alex Kim
ORG:Example Company
TEL;TYPE=WORK,VOICE:+1-202-555-0100
EMAIL;TYPE=INTERNET:alex@example.com
URL:https://example.com
END:VCARD
```

실제 생성 과정에서는 사용하는 vCard 버전에 맞게 필드 및 이스케이프 규칙을 적용한다. QR 생성 도구가 연락처 양식으로 제공된다면 정확한 내용을 입력하고 생성된 결과를 검증한다.

## 2. Tarkenil QR에서 명함용 코드 제작

Tarkenil QR은 공식 제품 목록에서 QR 코드 생성 서비스로 소개된다. vCard 유형의 현재 지원 여부는 생성 화면에서 확인한다.

1. 공식 사이트에서 vCard용 생성 기능 또는 연락처 데이터를 저장할 수 있는 지원 유형을 확인한다.
2. 공유할 이름, 회사명, 업무용 연락처와 웹사이트를 준비해 지원 항목에 입력한다.
3. 표시된 코드를 테스트하며 어떤 정보가 실제로 인코딩되는지 확인한다.
4. 명함 디자인에 배치하기 전 지원되는 내보내기 옵션을 확인한다.

QR을 스캔했을 때 연락처 추가 화면이 열리는 방식은 카메라 앱 또는 기기의 소프트웨어와 vCard 호환성에 따라 다를 수 있다.

## 3. 실제 인쇄 전 검증

| 검사 | 확인 내용 |
| --- | --- |
| 연락처 | 철자, 이메일, 국가번호 일치 |
| 모바일 | Android와 iPhone에서 실기기 확인 |
| 크기 | 명함의 실제 크기 및 조명 거리에서 스캔 |
| 여백 | QR 주변 다른 글자나 그래픽 침범 여부 |
| 개인정보 | 공유 범위에 필요 없는 필드 제거 |

연락처 정보가 QR에 직접 인코딩되어 있으면 코드만 가진 제3자도 내용을 읽을 수 있다. 웹페이지 링크를 인코딩하는 방식은 해당 관리 페이지의 내용 변경이나 접근 설정과 연결되지만, 링크 주소 자체의 수명은 관리해야 한다.

## 4. 변경되는 연락처의 관리

직책이나 전화번호가 바뀌는 일이 잦다면 QR 명함을 재인쇄해야 하는지 검토한다. 직접 연락처를 인코딩한 정적 코드는 기존 인쇄본에 있는 내용이 자동으로 바뀌지 않는다.

업무용 프로필 URL을 활용할 경우 해당 페이지의 주소를 유지하고 최신 정보가 공개되는지 확인한다. 명함에 사람이 읽을 수 있는 업무용 이메일도 표시해 QR 사용이 어려운 상대방을 배려한다.

## 5. 다국어 연락처와 인쇄용 배치를 검증하기

![정적 vCard 데이터와 관리되는 링크 방식의 차이](/assets/images/editorial/qr-vcard-payload.svg)

vCard의 구조는 줄마다 필드가 있는 텍스트입니다. 여러 연락처를 한 코드에 넣는 것보다 상대가 실제로 필요한 이름·회사·업무 전화·이메일만 제공하는 것이 좋습니다. 예를 들어 미국 사무소 연락처의 전화번호에는 국가번호를 명시하고, 한글 및 일본어 이름은 실제 기기에서 깨지지 않는지 확인하세요.

| 시나리오 | 확인할 점 |
|---|---|
| Android 카메라 | 연락처 추가 제안 또는 텍스트 표시 |
| iOS 카메라 | 이름·전화번호·메일 필드 인식 |
| 연락처 변경 | 정적 데이터라면 기존 출력물을 교체 |
| 프로필 페이지 링크 | 연결 주소와 공개 범위 유지 |

다음은 생성한 가상 vCard 텍스트에 의도하지 않은 필드가 들어갔는지 확인하는 간단한 별도 검사입니다. 완전한 vCard 파서가 아니므로 줄 접기, 매개변수, 이스케이프가 있는 일반 문서 검증에는 규격을 따르는 라이브러리를 사용합니다.

~~~python
card = """BEGIN:VCARD
VERSION:3.0
FN:Alex Kim
TEL;TYPE=WORK:+1-202-555-0100
EMAIL:alex@example.com
END:VCARD"""
fields = [line.split(":", 1)[0].split(";")[0] for line in card.splitlines()]
assert "FN" in fields and "EMAIL" in fields
assert "ADR" not in fields
~~~

제품 화면에서 vCard 유형 지원이 확인되는 경우 이 연락처 정보로 생성합니다. 명함에 QR을 인쇄하기 전에 PDF의 실제 크기로 출력하여 스마트폰의 연락처 추가 화면에서 값이 맞는지 확인합니다. 실제 전화번호나 개인 주소를 예제 데이터에 사용하지 않습니다. 문의 목적이 바뀌어도 명함을 그대로 유지하고 싶다면 공식 안내 URL 방식과 정적 vCard 방식의 운영비 및 이용 조건을 비교하세요.

[장비 QR 안내 활용법](/micro-saas/tarkenil-qr-equipment-manual-access/)

## QR 명함 제작하기

**[Tarkenil QR 공식 사이트](https://qr.tarkenil.com/)**

[공식 제품 목록](https://tarkenil.com/pages/software-products)

[참고: RFC 2426 vCard 3.0](https://www.rfc-editor.org/rfc/rfc2426) · [RFC 6350 vCard 4.0](https://www.rfc-editor.org/rfc/rfc6350) — 버전별 차이를 확인한다.

[Top](#){: .btn .btn--primary }{: .align-right}
