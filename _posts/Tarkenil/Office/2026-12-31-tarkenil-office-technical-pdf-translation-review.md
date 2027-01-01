---
title: "[Tarkenil Office] 기술 PDF 번역 검토: 수식·단위·표를 원본과 대조하는 방법"
excerpt: "연구·제조 기술문서에서 PDF 번역 품질을 검증하고 수식, 표, 단위와 용어를 체계적으로 보존하는 업무 흐름입니다."
categories:
  - "Tarkenil Office"
tags:
  - Tarkenil Office
  - PDF 번역
  - 기술문서
  - 연구실
  - 품질 검토
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /tarkenil-office/tarkenil-office-technical-pdf-translation-review/
---

## 번역문이 자연스러운데 기술 문서가 틀리는 경우

연구 논문이나 고객사 기술 사양서를 번역할 때 문장이 자연스러운지 확인하는 것만으로는 부족하다. 음수 부호, 첨자, 그리스 문자, 단위, 허용공차 및 그림 번호가 바뀌면 원문의 기술적 의미가 달라질 수 있다. 문장 번역과 자료 보존 검토를 별도의 작업으로 나눠야 한다.

## 1. 원본 문서에서 변경되면 안 되는 요소 표시

| 요소 | 원본 예시 | 검토 기준 |
| --- | --- | --- |
| 공차 | 10.00 ± 0.05 mm | 값·기호·소수점 유지 |
| 수식 | V = IR | 변수·첨자·연산 순서 유지 |
| 표 | Lot A, 18.2 MPa | 행과 열, 단위 일치 |
| 그림 | Fig. 4 | 번호 및 본문 참조 유지 |

단위 변환이 필요하면 자동으로 치환하지 않는다. 원래 단위와 변환 값을 함께 기록하고 계산 방식을 확인한다.

## 2. 원본과 번역본을 별도로 보관

```text
Specification/
  source_rev03.pdf
  terms_ko_en.xlsx
  translated_rev03_v01.docx
  review_log.xlsx
  approved_rev03_ko.pdf
```

한 번 번역한 문서의 원본 개정 번호를 유지한다. 고객사가 사양을 Rev04로 업데이트하면 기존 번역의 변경 범위부터 확인하여 Rev03의 번역이 그대로 적용되는지 판단한다. 원본과 번역본을 무조건 동일 파일명으로 덮어쓰지 않는다.

## 3. 용어집과 검토 기록을 작성

예를 들어 clearance는 제품에서 유격을 의미할 수도 있고 전기적 절연 거리 등을 의미할 수도 있다. 해당 문서의 분야와 문맥에서 용어를 선택한다.

| 원문 용어 | 번역 | 문맥 |
| --- | --- | --- |
| nominal diameter | 공칭 직경 | 가공 도면 |
| expanded uncertainty | 확장 불확도 | 교정 성적서 |
| tensile strength | 인장 강도 | 재료 시험 |

위 예시는 일반적인 용어이며 해당 분야에 정의된 표준 용어집이 있다면 이를 우선한다. 번역 변경 사유와 원문 페이지를 기록하면 검토 담당자 간 의견 차이를 정리하기 쉽다.

## 4. 최종 PDF를 읽는 순서

- 페이지 수와 개정 번호가 적절한지 확인.
- 표의 데이터 값, 소수점, 마이너스 부호와 단위 대조.
- 수식의 첨자, 분수 및 괄호가 정확한지 확인.
- 그림과 본문 참조를 실제로 따라갈 수 있는지 확인.
- 줄바꿈 때문에 표가 잘리거나 레이아웃이 겹치지 않는지 확인.

OCR로 인식한 문서를 사용하는 경우 인식 오류가 번역 오류처럼 보일 수 있으므로 핵심 숫자는 원본 PDF 이미지와 직접 대조한다.

## 5. 단위 변환 검증의 작은 사례

![원본 요소 추출, 용어 검토, 수치 대조, 번역 PDF 확인](/assets/images/editorial/office-technical-pdf-review.svg)

예를 들어 원문에 공칭 길이 10.00 mm, 허용 오차 ±0.05 mm가 있다고 가정합니다. 영어본에서 inch 단위를 추가할 경우 원래 mm도 표시하고, 1 inch = 25.4 mm라는 변환 계수를 적용합니다. 반올림한 표기와 실제 기술 기준을 구분합니다.

~~~python
from decimal import Decimal
mm=Decimal("10.00")
tolerance=Decimal("0.05")
scale=Decimal("25.4")
inch=mm/scale
tol_inch=tolerance/scale
print(inch.quantize(Decimal("0.0001")),
      tol_inch.quantize(Decimal("0.0001")))
assert (inch*scale).quantize(Decimal("0.01"))==mm
~~~

기대 출력은 0.3937 0.0020입니다. 변환된 허용공차의 소수점 자릿수가 달라지면 실제 허용 범위를 의도치 않게 넓히거나 좁힐 수 있으므로 제조 기준을 결정하는 원래 단위를 우선 명시하고, 변환 값의 표시 정밀도를 담당자가 검토합니다.

번역 원문의 개정 번호·해당 페이지·표 번호와 검토 대상 셀을 연결합니다. PDF 출력 후 원래 그림·수식·첨자·기호가 제대로 표시되는지 직접 비교하는 과정을 포함합니다. Tarkenil Office는 개발 중이며 위 예시는 일반 도구에서도 실행 가능한 검토 절차입니다.

## Tarkenil Office의 개발 방향

Tarkenil Office는 연구실과 제조업 현장의 문서, 스프레드시트 및 PDF 작업을 효율적으로 연결하는 것을 지향하는 개발 중인 데스크톱 오피스 소프트웨어다. 기술문서 번역 및 검토에서는 일반 텍스트 이외의 문서 요소도 중요하다.

이 글은 작업자와 검토자가 지금 적용할 수 있는 업무 흐름을 설명한다. 제품의 모든 기능이 출시되었거나 완전 자동 번역 검증을 제공한다는 의미는 아니다.

**[Tarkenil Office 제품 및 업무 사례 문의](https://tarkenil.com/pages/contact)**

[공개 소프트웨어 제품 확인](https://tarkenil.com/pages/software-products)

[Top](#){: .btn .btn--primary }{: .align-right}
