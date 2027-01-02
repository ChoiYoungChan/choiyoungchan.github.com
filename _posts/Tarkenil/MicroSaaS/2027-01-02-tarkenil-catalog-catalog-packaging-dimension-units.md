---
title: "[Micro SaaS] 카탈로그 상품 규격 오류 줄이기: mm·inch·포장단위 정규화"
excerpt: "B2B 제품의 단위 혼용, 치수 누락, 가격 기준 차이를 정리한 뒤 카탈로그로 검증하는 방법."
description: "B2B 제품의 단위 혼용, 치수 누락, 가격 기준 차이를 정리한 뒤 카탈로그로 검증하는 방법."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Catalog"
  - "제품 치수"
  - "데이터 정규화"
  - "B2B"
toc: true
toc_sticky: true
date: 2027-01-02 15:00:00 +0900
last_modified_at: 2027-01-02
permalink: /micro-saas/tarkenil-catalog-catalog-packaging-dimension-units/
---

## 문제부터 이해하기

같은 상품이라도 치수 단위가 다른 표를 합치면 실제 규격과 다른 카탈로그가 생성됩니다. 가령 길이 12를 12mm로 해석할지 12inch로 해석할지 명확하지 않으면 주문 오류와 반품으로 이어질 수 있습니다.
원본 값과 단위를 별도로 보관하고 표시 규칙을 하나로 정하면 가져오기 전부터 오류를 줄일 수 있습니다. 카탈로그는 정규화된 상품 데이터를 검토하고 전달하는 마지막 단계로 활용합니다.

![ 원본 수집 → 단위 통일 → 표 검증 → PDF 확인 ](/assets/images/editorial/tarkenil-catalog-catalog-packaging-dimension-units-ko.svg)

## 가상의 사례와 판단 기준

가상의 부품업체가 국내 표와 해외 거래처 표를 합쳐 30개의 규격을 정리합니다. 기본 표시 단위는 mm로 설정합니다.

| 점검 항목 | 예시 | 판단 기준 |
|---|---|---|
| 길이 | 2 inch = 50.8 mm | 1 inch = 25.4 mm |
| 포장 | 10개/박스 | 가격 기준 박스인지 확인 |
| 누락 | 직경 미기입 | 측정 전에는 빈 값 |

규격은 환산하되 반올림 오차가 필요한 공차를 침범하지 않도록 합니다. 가격은 환산한 치수와 별개로 단가·묶음·통화 기준을 명시합니다. 알 수 없는 값은 추정해서 넣지 않습니다.

## Tarkenil로 실행하는 방법

1. Excel에서 원래 치수, 단위, 표시용 규격을 구분하여 저장합니다. SKU별 중복과 필수값 누락을 확인합니다.
2. 표시용 설명에는 예를 들어 50.8 mm, 10개/박스처럼 단위를 포함시킵니다. Catalog 자체의 단위 자동 변환 기능을 가정하지 않습니다.
3. 가져오기 기능에서 상품명, SKU, 가격, 설명에 올바른 칼럼을 매칭하고 미리보기를 검토합니다.
4. 검수 완료 제품 목록의 PDF를 출력해 임의의 5개와 고위험 규격을 원본과 교차 점검합니다. 오류는 원본 표에서 수정하고 업데이트합니다.

## 효과 측정과 주의점

가상의 30품목에서 6개가 단위 누락이고 3개가 포장 기준 불명이라면 최대 9개 행을 검토 대상으로 표시합니다. 중복 오류가 있는 행은 한 번만 집계합니다. 출시 전 필수 규격 확인율 100%를 목표로 삼되 실제 데이터 확인이 필요합니다.
Catalog는 상품 정보를 정리·배포하는 도구이며 공학적 정확성, 공차 또는 계약상 규격 일치를 자동 보장하지 않습니다. 원본 사양서와 책임자 승인을 별도 유지합니다.

## 다음 단계

기존 상품 표의 단위와 포장 가격을 먼저 정리하고, Catalog에서 미리보기와 PDF로 검증해 보세요.

**[공식 제품 페이지에서 시작하기 — Tarkenil Catalog](https://catalog.tarkenil.com/)** · [Tarkenil 제품 목록](https://tarkenil.com/pages/software-products)

## 관련 실전 가이드

- [박람회 바이어 상담 자료 준비: 관심 상품만 담은 카탈로그와 공유 링크](/micro-saas/tarkenil-catalog-trade-show-session-catalog/)
- [상품 이미지 매칭 실수 방지: SKU 기반 파일 이름과 카탈로그 사진 검수](/micro-saas/tarkenil-catalog-product-photo-file-mapping-audit/)
- [단종 상품과 대체 SKU 안내: 주문 오류를 줄이는 카탈로그 정리](/micro-saas/tarkenil-catalog-discontinued-sku-replacement-catalog/)

[Top](#){: .btn .btn--primary }{: .align-right}