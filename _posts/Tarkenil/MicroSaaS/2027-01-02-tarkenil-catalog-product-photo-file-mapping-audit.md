---
title: "[Micro SaaS] 상품 이미지 매칭 실수 방지: SKU 기반 파일 이름과 카탈로그 사진 검수"
excerpt: "여러 제품의 사진이 서로 뒤바뀌지 않도록 SKU를 활용한 이미지 파일명·미리보기 검수 전략."
description: "여러 제품의 사진이 서로 뒤바뀌지 않도록 SKU를 활용한 이미지 파일명·미리보기 검수 전략."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Catalog"
  - "상품 사진"
  - "SKU"
  - "카탈로그 제작"
toc: true
toc_sticky: true
date: 2027-01-02 15:00:00 +0900
last_modified_at: 2027-01-02
permalink: /micro-saas/tarkenil-catalog-product-photo-file-mapping-audit/
---

## 문제부터 이해하기

비슷한 색이나 형태의 상품을 등록할 때 사진이 다른 SKU로 연결되는 오류가 발생합니다. 바이어가 잘못된 사진을 보고 주문하면 반품 가능성이 커지고 이미지 교정 비용도 증가합니다.
제품 이미지의 파일 이름과 상품 식별자를 일관되게 관리하면 검토의 기준이 생깁니다. Catalog의 공식 페이지는 상품과 사진의 연결 기능을 안내하지만, 실제 매칭 결과를 확인하는 작업은 필요합니다.

![ SKU 정의 → 사진 명명 → 미리보기 → 승인 PDF ](/assets/images/editorial/tarkenil-catalog-product-photo-file-mapping-audit-ko.svg)

## 가상의 사례와 판단 기준

가상의 가구 업체가 색상별 의자 18종을 판매합니다. 제품명은 같지만 SKU에는 색상 코드가 포함되어 있습니다.

| 점검 항목 | 예시 | 판단 기준 |
|---|---|---|
| SKU | CHAIR-04-BLK | 제품·색상 유일값 |
| 이미지 | CHAIR-04-BLK-front.jpg | 정면 사진과 색상 일치 |
| 잘못된 파일 | CHAIR-04.jpg | 색상이 불명확 |

SKU가 같아야 할 대표 이미지와 상세 사진을 분리하여 관리합니다. 파일명에 불필요한 공백이나 특수문자를 피하고, 동일 파일명이 다른 제품 폴더에 존재하면 사전 정리합니다.

## Tarkenil로 실행하는 방법

1. 상품별 유일한 SKU를 정하고 대표 사진에 대응되는 이름을 붙입니다. 실제 사진의 색상과 제품 정보를 확인합니다.
2. Catalog에서 상품 표를 가져온 뒤 공식 화면에 안내된 사진 연결·가져오기 방식을 확인합니다. 현재 인터페이스의 미리보기에서 해당 상품과 이미지가 일치하는지 검토합니다.
3. 제품명, SKU와 이미지가 한 화면에서 검토 가능한 카탈로그 양식을 선택합니다. 크롭되어 주요 특징이 사라지지 않는지 확인합니다.
4. PDF에서 대표 이미지와 SKU를 전수 비교하고, 오류가 있으면 원본 사진 연결을 수정한 뒤 다시 출력합니다.

## 효과 측정과 주의점

가상의 18상품에서 3개의 사진이 잘못 연결되었다면 오류율 3/18≈16.7%입니다. 매칭 수정 후 같은 18개를 다시 확인하며, 사진이 누락된 경우와 잘못 연결된 경우를 구분합니다.
공개할 수 없는 고객 이미지나 권리 없는 제조사 이미지를 사용하지 않습니다. 색상 표현은 모니터·조명에 따라 달라질 수 있으므로 상품의 정확한 색상 코드와 규격을 함께 제공합니다.

## 다음 단계

상품 사진이 많은 경우 5개 SKU부터 일치하는지 점검하고 이미지 파일명 규칙을 확정해 보세요.

**[공식 제품 페이지에서 시작하기 — Tarkenil Catalog](https://catalog.tarkenil.com/)** · [Tarkenil 제품 목록](https://tarkenil.com/pages/software-products)

## 관련 실전 가이드

- [박람회 바이어 상담 자료 준비: 관심 상품만 담은 카탈로그와 공유 링크](/micro-saas/tarkenil-catalog-trade-show-session-catalog/)
- [카탈로그 상품 규격 오류 줄이기: mm·inch·포장단위 정규화](/micro-saas/tarkenil-catalog-catalog-packaging-dimension-units/)
- [단종 상품과 대체 SKU 안내: 주문 오류를 줄이는 카탈로그 정리](/micro-saas/tarkenil-catalog-discontinued-sku-replacement-catalog/)

[Top](#){: .btn .btn--primary }{: .align-right}