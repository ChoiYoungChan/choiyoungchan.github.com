---
title: "[Micro SaaS] 엑셀·CSV 상품 목록을 PDF 카탈로그로 만드는 방법: Tarkenil Catalog"
excerpt: "SKU, 상품명, 가격 등 제품 정보를 PDF 또는 공유 링크 형태의 상품 카탈로그로 정리하는 방법입니다."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Catalog"
  - "상품 카탈로그"
  - "CSV"
  - "Excel"
  - "B2B"
  - "가격표"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /micro-saas/tarkenil-catalog-excel-csv/
---

## 상품이 많아질 때 카탈로그를 일일이 수정해야 할까요?

B2B 납품 업무나 온라인 쇼핑몰 운영에서 상품 목록을 정리해 고객에게 전달해야 할 때가 있습니다. 상품이 늘어날수록 제품명과 가격을 디자인 파일로 하나씩 옮기고, 단가가 바뀔 때 재편집하는 시간이 늘어납니다.

상품 정보의 원본과 고객에게 제공하는 카탈로그를 분리하여 관리하면 최신 자료를 찾고 유지하기 쉬워집니다.

## Tarkenil Catalog란?

Tarkenil Catalog는 Excel 또는 CSV로 정리된 제품 목록을 카탈로그, B2B 상품 안내서(Line Sheet), 가격표로 변환할 수 있는 웹서비스입니다. PDF와 공유 링크 형태를 공식 제품 안내에서 제공합니다.

## 1. 제품 정보를 구조화합니다

엑셀에서 한 행에 제품 하나를 배치하고 열마다 의미를 통일합니다.

```csv
SKU,상품명,규격,공급가격
A001,수납 상자,소형,12000
A002,수납 상자,중형,18000
A003,수납 상자,대형,25000
```

위 열은 설명용 예시입니다. 실제 업로드 필드와 매핑은 서비스 양식을 확인하세요. 같은 상품명이라도 크기나 포장 단위가 다르면 별도의 SKU로 관리합니다.

## 2. 가격 표시 기준을 정합니다

공급 가격과 소비자 가격을 한 열에 섞지 않습니다. B2B 자료라면 통화, 세금 포함 여부, 최소 주문 수량 등의 거래 조건을 별도 관리합니다.

예를 들어 공급가격 12,000원과 소비자가 20,000원이 혼동되면 고객 문의 이후 가격을 다시 설명해야 할 수 있습니다.

## 3. 상품 목록을 가져옵니다

Excel이나 CSV로 정리한 정보를 Tarkenil Catalog에서 사용하여 상품 안내 자료를 구성합니다. 제품명·규격·단가가 일관되게 표시되는지 확인합니다.

## 4. 공유 형태를 선택합니다

| 형태 | 활용 예시 |
| --- | --- |
| PDF 카탈로그 | 이메일 첨부, 미팅 자료 |
| 공유 링크 | 온라인 상품 안내 |
| Line Sheet | 도매 고객용 상품 및 거래 조건 |
| 가격표 | 상품 코드별 단가 확인 |

공급 단가가 자주 변경되면 배포 자료 작성일을 함께 표시합니다. 공유 링크도 고객에게 표시되는 정보가 최신 원본과 맞는지 확인합니다.

## 품목 데이터가 바뀌더라도 관리하기 쉬운 구조

카탈로그를 단순히 디자인 파일로만 관리하지 않고 제품의 원본 정보를 표 형태로 유지하는 것이 핵심입니다. 상품 정보를 한 곳에서 관리하면 안내서, PDF, 가격표 등 여러 자료에 활용하기 수월합니다.

## 예시: 도매 카탈로그의 가격 오류 줄이기

![상품 원본에서 검증과 PDF/공유 링크까지](/assets/images/editorial/catalog-excel-workflow.svg)

10개 제품 가운데 한 품목은 박스 단위, 나머지는 낱개 단위로 판매한다고 가정합니다. 가격표에는 SKU뿐 아니라 거래 단위를 두는 것이 중요합니다. 별도의 내부 관리 표에 currency, unit, min_order, effective_date 컬럼을 두면 서로 다른 조건을 섞는 실수를 줄일 수 있습니다.

아래 Python 예시는 서비스 업로드 전 CSV의 SKU 중복 및 음수 가격을 검사합니다. Tarkenil Catalog의 API가 아니라 자체 검증 스크립트입니다.

~~~python
import csv
from decimal import Decimal, InvalidOperation
from io import StringIO

data = """SKU,name,price
A001,Small box,12000
A002,Medium box,18000
A001,Large box,-500
"""
seen = set()
for row in csv.DictReader(StringIO(data)):
    sku = row["SKU"].strip()
    if not sku or sku in seen:
        print("Invalid or duplicate SKU:", sku)
    seen.add(sku)
    try:
        price = Decimal(row["price"])
        if not price.is_finite() or price < 0:
            print("Invalid price:", sku)
    except InvalidOperation:
        print("Non-numeric price:", sku)
~~~

예상 출력은 A001의 중복과 잘못된 가격입니다. 실제 CSV에서는 UTF-8 인코딩, 쉼표를 포함하는 상품명, SKU 앞자리 0 보존, 통화와 소수 자리수도 확인합니다. 엑셀에서 SKU를 숫자로 변환해 버리면 앞자리 0이 사라질 수 있습니다.

## 배포 전 확인표

하나의 PDF를 만들고 표의 3개 SKU를 임의로 선택합니다. 원본 단위, 가격, 이미지와 일치하는지 확인 후 공유 링크를 로그아웃 상태에서 열어 봅니다. 고객별 비공개 공급가는 공개 링크에 포함하지 않습니다. 정기 단가 변경이 있는 경우 버전과 적용일을 기록한 후 기존 자료의 교체도 챙겨야 합니다.

정량 검증: 상품 수, 중복 SKU 수, 표시 오류 수, 변경 작업 시간을 기록해 다음 카탈로그 생성에 활용하세요.

**[Tarkenil Catalog 공식 사이트에서 시작하기](https://catalog.tarkenil.com/)**

[공식 소프트웨어 제품 목록](https://tarkenil.com/pages/software-products)

[Top](#){: .btn .btn--primary }{: .align-right}
