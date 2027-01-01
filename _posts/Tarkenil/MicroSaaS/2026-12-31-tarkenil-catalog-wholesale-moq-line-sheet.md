---
title: "[Micro SaaS] 도매 거래용 Line Sheet 작성법: MOQ·포장 단위·공급가 정리와 Tarkenil Catalog"
excerpt: "B2B 거래처에 보내는 상품 공급 자료에서 SKU, MOQ, 포장 및 가격 단위를 명확하게 정리하는 방법과 Catalog 활용 예시입니다."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Catalog"
  - B2B
  - 도매
  - Line Sheet
  - MOQ
  - 상품 자료
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /micro-saas/tarkenil-catalog-wholesale-moq-line-sheet/
---

## 거래처가 가격표를 받아도 다시 문의하는 이유

도매 영업에서 가격표에 공급 단가만 표시하면 거래처가 실제 주문 금액을 계산하기 어렵다. 최소 주문 수량(MOQ), 박스당 수량, 납기, 통화와 세금 기준이 모호하면 반복적으로 이메일을 주고받게 된다.

Line Sheet는 거래처가 제품 및 공급 조건을 빠르게 검토하도록 돕는 상품 자료다. 화려한 이미지보다 상품 식별과 거래에 필요한 정보가 일관되게 정리되어 있는지가 중요하다.

## 1. 주문 단위부터 정의한다

아래는 설명을 위한 가상의 제품 목록이다.

| SKU | 제품 | 개당 공급가 | 박스당 수량 | MOQ |
| --- | --- | ---: | ---: | ---: |
| P-101 | 소형 수납함 | $4.50 | 12개 | 24개 |
| P-102 | 중형 수납함 | $7.20 | 8개 | 16개 |
| P-103 | 대형 수납함 | $12.00 | 6개 | 12개 |

P-101의 MOQ가 24개라면 최소 2박스 주문을 의미하며, 상품 금액은 $108이다. 배송비, 세금 및 기타 비용은 별도 정의한다. 단가가 박스 기준인지 개당 기준인지 혼동하지 않도록 열에 명시한다.

## 2. 공급 자료를 위한 원본 표 만들기

```csv
sku,name,unit_wholesale_usd,units_per_case,minimum_units
P-101,Small Storage Box,4.50,12,24
P-102,Medium Storage Box,7.20,8,16
P-103,Large Storage Box,12.00,6,12
```

위 표 형식은 데이터 구조를 설명하는 예시이며 특정 서비스가 모든 열을 자동 인식한다는 의미는 아니다. 실제 가져오기 기능이 지원하는 필드 매핑을 확인하고 별도 거래 조건이 필요한 경우 안내문에 함께 기재한다.

Excel에서 D열에 박스 수량, E열에 최소 주문 개수를 넣었다면 `=ROUNDUP(E2/D2,0)`로 올림 박스 수량을 구할 수 있다. 정확한 주문 단위는 판매 조건과 일치해야 한다.

## 3. Tarkenil Catalog로 자료 구성

Tarkenil Catalog는 Excel·CSV 상품 정보를 이용해 카탈로그, Line Sheet 및 가격표를 만들고 PDF나 링크로 공유하기 위한 웹서비스다.

1. 상품 코드, 이름, 가격을 일관된 원본 표로 작성한다.
2. Catalog에서 상품 목록을 활용해 도매용 자료를 구성하고 지원되는 표시 형식에 거래 조건을 맞춘다.
3. 내보내기 또는 공유 전에 세 가지 SKU를 임의로 선택해 숫자, 규격, 거래 조건이 원본과 일치하는지 검사한다.
4. PDF 또는 공유 링크를 거래처에 전달하고 가격 적용일을 함께 안내한다.

## 4. 자료의 신뢰를 높이는 체크리스트

- 제품 이미지와 실제 SKU 매칭 확인.
- 공급가 통화 및 세금 포함 여부 명시.
- 납기와 최소 발주 단위를 실제 계약 조건으로 표현.
- 할인, 운임, 결제 조건을 확정된 경우에만 기재.
- 구버전 자료를 돌려 쓰지 않도록 작성일·버전 관리.

Line Sheet를 받았다고 거래가 성립한 것은 아니다. 최종 주문 전에 수량, 배송지, 공급 가능 여부 및 가격 조건을 별도로 확정한다.



![도매 주문 단위 — 요청 25개 — 12개 × 3박스 — 36개 · $162](/assets/images/editorial/tarkenil-catalog-wholesale-moq-line-sheet-deep-dive.svg)

*도매 주문 단위 개념도 (설명용).* 

## 5. 발주 수량과 거래처에게 제시할 금액

MOQ 25개, 포장 단위 12개라면 기준을 만족하는 최초 주문은 36개다. 25개를 그대로 주문할 수 있는 것은 아니다. 낱개 판매 허용 여부와 박스 단위 제한을 계약에서 명확히 정한다.

~~~python
from decimal import Decimal
def quote(unit_price, requested, case_size, moq):
    if case_size <= 0 or moq < 1 or requested < 1:
        raise ValueError("positive quantity required")
    units = max(requested, moq)
    cases = (units + case_size - 1) // case_size
    actual = cases * case_size
    return cases, actual, Decimal(unit_price) * actual

assert quote("4.50", 25, 12, 24) == (3, 36, Decimal("162.00"))
assert quote("4.50", 12, 12, 24) == (2, 24, Decimal("108.00"))
~~~

이 코드는 포장 단위별 올림 정책의 예다. 실제 고객이 주문 수량 변경에 동의해야 최종 주문으로 확정한다. Excel에서는 요청 수량이 F2에 있다면 =ROUNDUP(MAX(E2,F2)/D2,0)*D2로 올림 수량을 계산할 수 있다.

## 6. 해외 거래용 자료의 버전 관리

미국 달러와 원화를 함께 쓰지 말고 각 가격표에 적용 통화 및 효력 시작일을 명시한다. 공급 조건은 EXW/FCA 등 실제 계약과 일치해야 하며 무료 배송으로 임의 표기하지 않는다. SKU는 제품명 변경 후에도 유지하고, 이미지가 변경됐거나 가격이 변동되면 담당자가 원본 표에서 수정한 뒤 Catalog 자료를 다시 구성한다. 공유 전 P-101 36개 $162, P-102 16개 $115.20, P-103 12개 $144의 예시 주문을 견적서와 교차 확인하면 단가 단위 오류를 줄일 수 있다.

위 결과는 가상 공급 조건을 기반으로 한 계산 예시다. Catalog의 PDF 및 링크 공유를 활용하되 실제 재고, 발주 및 결제 확정은 각각의 업무 시스템에서 확인한다.

## 도매 상품 자료를 더 빠르게 준비하세요

상품 목록이 늘어나더라도 Excel·CSV 제품 데이터를 바탕으로 가격 자료의 구조를 유지하면 업데이트와 검토가 쉬워진다. 도매 고객용 제품 안내 자료를 만들고 싶다면 Catalog의 실제 지원 기능과 가격을 공식 사이트에서 확인해 보세요.

**[Tarkenil Catalog 공식 사이트](https://catalog.tarkenil.com/)**

[공식 소프트웨어 목록](https://tarkenil.com/pages/software-products)
