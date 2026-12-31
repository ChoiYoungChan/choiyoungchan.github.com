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
last_modified_at: 2027-01-01 01:28:20 +0900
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

Tarkenil QR에는 vCard와 같은 목적별 QR 코드 생성 페이지가 제공된다.

1. 공식 사이트에서 vCard용 생성 기능을 찾는다.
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

## QR 명함 제작하기

**[Tarkenil QR 공식 사이트](https://qr.tarkenil.com/)**

[공식 제품 목록](https://tarkenil.com/pages/software-products)

[참고: RFC 2426 vCard 3.0](https://www.rfc-editor.org/rfc/rfc2426) · [RFC 6350 vCard 4.0](https://www.rfc-editor.org/rfc/rfc6350) — 버전별 차이를 확인한다.
