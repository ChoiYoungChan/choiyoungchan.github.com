---
title: "[Micro SaaS] 단종 상품과 대체 SKU 안내: 주문 오류를 줄이는 카탈로그 정리"
excerpt: "단종 제품의 대체 상품을 검증하고 쇼핑·영업 카탈로그에 현재 유효한 품목만 제공하는 워크플로."
description: "단종 제품의 대체 상품을 검증하고 쇼핑·영업 카탈로그에 현재 유효한 품목만 제공하는 워크플로."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Catalog"
  - "단종 상품"
  - "제품 라이프사이클"
  - "SKU 관리"
toc: true
toc_sticky: true
date: 2027-01-02 15:00:00 +0900
last_modified_at: 2027-01-02
permalink: /micro-saas/tarkenil-catalog-discontinued-sku-replacement-catalog/
---

## 문제부터 이해하기

단종되었지만 과거 PDF에서 여전히 볼 수 있는 품목은 혼선을 일으킵니다. 바이어가 예전 SKU를 주문하면 재고 확인과 대체 안내부터 다시 진행해야 합니다.
상품 수명주기 상태를 원본 표에서 분리하고, 승인된 대체 SKU로 연결하면 과거 상품을 찾는 사람에게 필요한 정보를 제시할 수 있습니다. 단, 대체품의 호환성은 확인된 정보로만 안내해야 합니다.

![ 단종 식별 → 대체 검증 → 목록 갱신 → 배포 자료 ](/assets/images/editorial/tarkenil-catalog-discontinued-sku-replacement-catalog-ko.svg)

## 가상의 사례와 판단 기준

가상의 센서 업체가 전체 100품목 가운데 5개를 단종합니다. 세 품목은 승인 대체품이 있고 두 품목은 아직 없습니다.

| 점검 항목 | 예시 | 판단 기준 |
|---|---|---|
| S-010 | S-110으로 대체 | 핀 배열·전압 확인 |
| S-020 | 대체품 없음 | 문의 후 검토 |
| S-030 | 재고 소진 예정 | 현재 판매 상태 표시 |

대체품으로 링크된 제품의 규격이 기존 설비와 항상 호환되는 것은 아닙니다. 대체 관계에는 검증 담당자와 날짜를 넣고, 호환 조건과 예외를 명시합니다.

## Tarkenil로 실행하는 방법

1. 원본 스프레드시트에 SKU·상태·단종일·승인 대체품·호환 조건을 기록합니다.
2. 현재 판매 가능한 제품은 일반 카탈로그에 포함하고, 단종 및 대체 안내가 필요한 제품은 관련 설명을 표시용 데이터로 정리합니다.
3. Catalog에서 상품 목록을 가져오거나 SKU 기준 업데이트 기능을 사용할 때 미리보기로 변경된 행을 비교합니다.
4. 새 PDF와 공개 링크의 제품 정보를 검증한 뒤 최신 버전의 안내 자료로 공유합니다. 이전 PDF가 자동으로 변경되는 것은 아니므로 배포 날짜를 관리합니다.

## 효과 측정과 주의점

가상의 주문 40건 가운데 4건이 단종 SKU 문의이고 새로운 자료 적용 후 동일한 기간에 1건이라면 문의율은 10%에서 2.5%로 바뀝니다. 거래량과 시즌이 비슷한지 확인해야 하며, 이 수치는 가상의 예입니다.
기술 호환성과 공급 가능 여부를 판매 담당자가 최종 확인하고 가격 또는 납기를 확정합니다. 과거 주문의 기록은 유지하며 단종 SKU를 다른 제품에 재사용하지 않습니다.

## 다음 단계

단종 상태와 대체품을 표로 정리한 다음 Catalog를 이용해 현재 안내 자료를 생성해 보세요.

**[공식 제품 페이지에서 시작하기 — Tarkenil Catalog](https://catalog.tarkenil.com/)** · [Tarkenil 제품 목록](https://tarkenil.com/pages/software-products)

## 관련 실전 가이드

- [박람회 바이어 상담 자료 준비: 관심 상품만 담은 카탈로그와 공유 링크](/micro-saas/tarkenil-catalog-trade-show-session-catalog/)
- [카탈로그 상품 규격 오류 줄이기: mm·inch·포장단위 정규화](/micro-saas/tarkenil-catalog-catalog-packaging-dimension-units/)
- [상품 이미지 매칭 실수 방지: SKU 기반 파일 이름과 카탈로그 사진 검수](/micro-saas/tarkenil-catalog-product-photo-file-mapping-audit/)

[Top](#){: .btn .btn--primary }{: .align-right}