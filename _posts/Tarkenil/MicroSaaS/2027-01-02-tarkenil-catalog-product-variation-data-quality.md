---
title: "[Micro SaaS] 옵션 상품 100개도 헷갈리지 않게: SKU와 카탈로그 데이터 정리법: Tarkenil Catalog"
excerpt: "색상·크기 옵션과 상품 코드를 명확히 정리하여 카탈로그의 표시 오류를 줄이는 방법입니다."
description: "색상·크기 옵션과 상품 코드를 명확히 정리하여 카탈로그의 표시 오류를 줄이는 방법입니다."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Catalog"
  - "SKU"
  - "상품 옵션"
  - "상품 데이터"
toc: true
toc_sticky: true
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
permalink: /micro-saas/tarkenil-catalog-product-variation-data-quality/
---

## 같은 상품명인데 색상도 가격도 다를 때

상품 30종에 크기와 색상 옵션까지 있다면 실제 판매 단위는 훨씬 많아질 수 있습니다. 상품명만으로 데이터를 관리하면 카탈로그에서 잘못된 가격이 표시되거나 거래처가 어떤 옵션을 주문했는지 찾기 어려워집니다. 카탈로그 디자인에 앞서 SKU(재고 관리 코드)를 기준으로 판매 가능한 옵션을 구분하는 것이 좋습니다.

![Tarkenil Catalog 업무 활용 흐름: SKU variants → Validate CSV → Catalog output (설명용 개념도)](/assets/images/micro-saas/20270102/tarkenil-catalog-product-variation-data-quality.svg)

*업무 흐름 개념도 (실제 제품 화면 아님)*

## 제품 목록을 카탈로그로 변환하기

Tarkenil Catalog는 Excel 또는 CSV 상품 목록을 카탈로그, 라인시트 또는 가격표로 구성해 PDF나 공유 링크 형태로 활용하는 서비스입니다. 데이터 자체의 중복 여부나 사진과 규격의 정확성은 입력 전에 확인해야 합니다.

## 1. 판매 단위별 행을 준비합니다

다음은 가상의 가방 상품 데이터입니다.

| SKU | 상품명 | 옵션 | 도매 단가 | 통화 |
|---|---|---|---:|---|
| BG01-BLK-S | 파우치 | 검정 / 소형 | 8,000 | KRW |
| BG01-BLK-L | 파우치 | 검정 / 대형 | 10,000 | KRW |
| BG01-BLU-S | 파우치 | 파랑 / 소형 | 8,000 | KRW |
| BG01-BLU-L | 파우치 | 파랑 / 대형 | 10,000 | KRW |

가격을 옵션마다 명시하고 통화는 별도 열에 둡니다. 사진 파일명에 동일한 SKU를 사용하는 식으로 원본 자료와 코드 대응표를 관리하면 제작자가 잘못된 이미지에 가격을 붙이는 실수를 줄일 수 있습니다. 이 표는 준비용 예시이며 실제 가져오기 필드는 공식 서비스에서 확인합니다.

## 2. 데이터를 검수하고 문서를 만듭니다

1. 원본 Excel 표에서 SKU 빈 값과 중복을 필터링합니다.
2. 규격 단위나 색상 명칭을 통일하고, 판매 가격과 공급 가격을 분리합니다.
3. 각 이미지 파일과 상품 코드의 대응 관계, 사용 권한, 해상도를 확인합니다.
4. Tarkenil Catalog 공식 사이트에서 허용되는 파일 형식과 항목 매핑을 확인하고 준비한 목록으로 카탈로그를 구성합니다.
5. 생성한 PDF 또는 공유 링크에서 옵션별 상품명·규격·가격이 원본과 일치하는지 검수합니다.

## 3. 오류율을 계산해 개선합니다

가령 100개 옵션 중 8개의 규격이 누락되고, 그중 3개는 가격도 틀렸다면 규격 또는 가격 오류가 있는 판매 단위는 최소 8개입니다. 중복 집계를 방지하기 위해 SKU별 오류 여부를 확인하고 오류 SKU 수를 전체 SKU 수로 나눕니다. PDF에서 누락된 행이나 잘린 이미지도 살펴보세요. 정확한 상품 정보가 거래처의 빠른 주문을 돕습니다.

**[Tarkenil Catalog에서 상품 문서 만들기](https://catalog.tarkenil.com/)** · [공식 제품 목록](https://tarkenil.com/pages/software-products)

## 관련 활용 글

- [[Micro SaaS] 시즌별 추천 상품 카탈로그를 빠르게 만드는 실무 방법: Tarkenil Catalog](/micro-saas/tarkenil-catalog-seasonal-assortment-merchandising/)
- [[Micro SaaS] 해외 바이어 미팅 전 상품 자료를 맞춤 구성하는 법: Tarkenil Catalog](/micro-saas/tarkenil-catalog-regional-buyer-meeting-kit/)
- [Tarkenil Catalog 기존 활용 사례](/micro-saas/tarkenil-catalog-wholesale-moq-line-sheet/)
