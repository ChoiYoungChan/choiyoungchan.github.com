---
title: "[Tarkenil Office] CSV 실험·업무 데이터로 월별 KPI 보고서를 만드는 방법"
excerpt: "CSV 원본에서 단위, 결측값, 월별 집계 및 데이터 시각화의 정확성을 유지하는 보고 업무를 정리합니다."
categories:
  - "Tarkenil Office"
tags:
  - Tarkenil Office
  - CSV
  - KPI
  - 데이터 분석
  - 보고서
toc: true
toc_sticky: true
date: 2027-01-01 00:57:26 +0900
last_modified_at: 2027-01-02
permalink: /tarkenil-office/tarkenil-office-csv-monthly-kpi-report/
---

## 서로 다른 팀의 CSV를 합쳐도 올바른 KPI가 나오지 않는 이유

제조, 운영 또는 실험 데이터를 CSV로 내려받은 뒤 월별 보고서로 정리할 때, 숫자 형식과 날짜가 서로 다르면 집계 결과가 왜곡될 수 있다. 원본 파일이 여러 개라면 헤더와 식별자, 누락값의 의미도 확인해야 한다.

CSV는 표 형식의 데이터를 전달하는 파일이다. 열의 타입과 의미, 단위, 계산 규칙은 파일 자체가 반드시 보장해 주지 않는다.

## 1. 데이터 계약부터 작성

```csv
date,site,orders,returned
2026-11-10,A,120,3
2026-11-15,B,80,2
2026-12-10,A,150,2
2026-12-15,B,100,4
```

가상의 주문 및 반품 집계 예다. date는 연-월-일, orders와 returned는 0 이상의 정수로 정의한다. 단, 실제 반품이 과거 주문에 대응하는 경우 동일 월 주문을 분모로 쓰는 비율이 코호트 반품률과 같지 않을 수 있다. 지표의 의미를 먼저 결정한다.

## 2. 월별 합계와 비율을 계산

| 월 | 주문 합계 | 반품 합계 | 동월 주문 대비 반품 건수 |
| --- | ---: | ---: | ---: |
| 11월 | 200 | 5 | 2.5% |
| 12월 | 250 | 6 | 2.4% |

비율 계산은 합계 반품/합계 주문으로 수행했다. 사업장별 비율을 단순 평균하는 것과 차이가 날 수 있다. 입력 행의 합이 기준 집계와 일치하는지 우선 검사하고, 계산 규칙에 대해 보고서에 설명한다.

## 3. 결측값과 중복 기록

숫자가 비어 있는 행은 실제 0인지 미입력인지 구분한다. 미입력 값을 모두 0으로 변환하면 반품이나 생산량이 실제보다 작게 집계될 수 있다. 중복 행도 데이터의 고유 키를 확인하지 않고 제거하면 실제 서로 다른 거래를 누락할 수 있다.

종합 표에서 제외한 행이 있다면 행 수와 제외 이유를 남겨 나중에 집계 결과를 설명할 수 있도록 한다.

## 4. 대시보드와 문서에 활용

원본 CSV, 분석표, 그래프 및 보고서에 기준 월과 수정일을 일치시킨다. 주문량은 막대그래프로 비교하고 비율은 필요 시 별도로 표시한다. 다른 단위를 한 축에 혼합하거나 축 기준을 변경하면 독자가 결과를 오해할 수 있다.

보고서에서 "전월 대비 25% 증가"라고 표현할 경우 계산식 (250-200)/200=0.25를 실제 값과 함께 대조한다. 분모가 0인 월은 증가율을 정의할 수 없는 이유를 명시한다.

## 5. CSV를 읽어 월별 합계를 실제로 검증하기

![CSV 원본에서 월별 집계 및 KPI 보고서로 이어지는 과정](/assets/images/editorial/office-csv-monthly-kpi.svg)

다음 예시는 앞의 가상 주문 데이터를 Python 표준 라이브러리로 합산한 것입니다. 제품의 자동 분석 기능이 아니라 CSV 결과를 검증하는 독립적인 방법입니다.

~~~python
from collections import defaultdict
from datetime import date
from io import StringIO
from decimal import Decimal
import csv

raw = """date,site,orders,returned
2026-11-10,A,120,3
2026-11-15,B,80,2
2026-12-10,A,150,2
2026-12-15,B,100,4
"""
monthly = defaultdict(lambda: [0,0])
for row in csv.DictReader(StringIO(raw)):
    month = date.fromisoformat(row["date"]).isoformat()[:7]
    orders = int(row["orders"])
    returned = int(row["returned"])
    if orders < 0 or returned < 0:
        raise ValueError("negative count")
    monthly[month][0] += orders
    monthly[month][1] += returned
assert monthly["2026-11"] == [200,5]
assert monthly["2026-12"] == [250,6]
for month,(orders,returns) in sorted(monthly.items()):
    rate = Decimal(returns)*100/Decimal(orders) if orders else None
    print(month,orders,returns,rate)
~~~

기대 출력은 2026-11 200 5 2.5와 2026-12 250 6 2.4입니다. 날짜 형식과 정수 변환 오류는 명시적으로 드러나며 빈 문자열을 0으로 해석하지 않습니다. 실제 월별 반품량이 동일 월 주문량보다 클 수 있는 업무라면 반환 수가 주문보다 크다는 이유만으로 제거하지 않습니다.

### 보고서 배포 체크

CSV 개정 번호, 월별 합계, 계산식, 표시 정밀도와 그래프 범위를 하나의 검토표로 연결하세요. 부서 간 시간대가 다르거나 주문 발생과 집계 시점이 다르면 기준 시간대를 정해야 합니다. 새 원본으로 수정한 경우 기존 PDF의 수치와 그래프도 변경되었는지 확인합니다.

## Tarkenil Office 업무 활용 방향

Tarkenil Office는 문서와 CSV·스프레드시트 및 데이터 시각화 작업을 연결하는 효율을 높이는 개발 중인 데스크톱 오피스 소프트웨어다. 여러 도구를 오가더라도 계산에 사용하는 데이터와 결과 보고서가 일치해야 한다.

이 글의 사례는 현재 일반 오피스 소프트웨어로도 적용할 수 있는 업무 흐름이며, 특정 자동 집계 기능의 상용 출시를 의미하지 않는다.

**[Tarkenil Office 업무 활용 문의](https://tarkenil.com/pages/contact)**

[공개 소프트웨어 제품 목록](https://tarkenil.com/pages/software-products)

[Top](#){: .btn .btn--primary }{: .align-right}
