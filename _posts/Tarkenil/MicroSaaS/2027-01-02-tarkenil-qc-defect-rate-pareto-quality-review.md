---
title: "[Micro SaaS] 검사 보고서를 활용해 불량률과 개선 우선순위를 계산하는 방법: Tarkenil QC"
excerpt: "제조 검사 기록을 바탕으로 검사 수량, 불량품 수, 불량 유형을 구분하고 외부 CSV를 분석하는 예제입니다."
description: "제조 검사 기록을 바탕으로 검사 수량, 불량품 수, 불량 유형을 구분하고 외부 CSV를 분석하는 예제입니다."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil QC"
  - "불량률"
  - "파레토"
  - "품질 개선"
toc: true
toc_sticky: true
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
permalink: /micro-saas/tarkenil-qc-defect-rate-pareto-quality-review/
---

## 매일 보고서를 만들지만 어떤 문제부터 개선해야 할지 모르겠다면

검사 결과가 여러 보고서에 흩어져 있다면 단순 합계만으로 품질 변화를 파악하기 어렵습니다. 검사 수량이 늘어 불량 건수가 많아졌을 수도 있고, 한 제품에서 여러 결함이 발견되었을 수도 있기 때문입니다.

![Tarkenil QC 업무 활용 흐름: Inspection records → Defect counts → Priority analysis (설명용 개념도)](/assets/images/micro-saas/20270102/tarkenil-qc-defect-rate-pareto-quality-review.svg)

*업무 흐름 개념도 (실제 제품 화면 아님)*

## 기록에서 개선 과제로 연결하기

Tarkenil QC는 제조 검사를 휴대전화로 기록하고 PDF 보고서를 작성하는 웹서비스입니다. PDF에 기록한 실제 결과를 바탕으로 별도의 분석용 표를 만들어 불량률과 유형별 발생 횟수를 계산할 수 있습니다. 아래 CSV는 자체 작성하는 분석용 예시이며 QC의 CSV 내보내기 기능을 설명하는 것이 아닙니다.

## 1. 불량품 수와 결함 수를 구분합니다

```csv
batch,inspected,defective
A,100,3
B,80,5
C,120,4
```

총 검사 수량은 300개, 불량품은 12개이므로 전체 불량률은 4%입니다. 각 배치의 불량률을 단순 평균하면 검사 수량 차이가 반영되지 않으므로 전체 합계로 계산합니다.

## 2. 결함 유형을 별도로 집계합니다

| 가상 결함 유형 | 발생 횟수 |
|---|---:|
| 긁힘 | 8 |
| 체결 불량 | 4 |
| 변형 | 3 |

발생 횟수 합계는 15건입니다. 불량품 12개와 다른 이유는 한 제품에서 복수 결함이 발생할 수 있기 때문입니다. 긁힘이 전체 결함 15건 중 8건, 약 53%로 가장 많습니다. 빈도 높은 결함부터 원인 분석을 검토하되 조치의 긴급성도 별도로 평가해야 합니다.

## 3. 다음 주의 결과를 같은 기준으로 비교하세요

검사 기간, 표본 크기, 결함 정의를 고정하고 제품·설비별로 구분합니다. 누락 검사는 0건의 불량으로 처리하지 않습니다. 소수 표본의 변동만으로 개선 효과를 단정하지 말고 충분한 데이터를 검토하세요.

이 예제는 품질 개선 회의에 사용할 수 있는 가상의 분석이며 제품이 불량 원인을 자동 판정하거나 통계 분석을 제공한다는 의미는 아닙니다.

**[Tarkenil QC 시작하기](https://qc.tarkenil.com/)** · [공식 제품 목록](https://tarkenil.com/pages/software-products)

## 관련 활용 글

- [[Micro SaaS] 인터넷이 끊기는 제조 현장에서 검사 기록을 관리하는 방법: Tarkenil QC](/micro-saas/tarkenil-qc-offline-field-inspection/)
- [[Micro SaaS] 제조 교대 근무의 초품 검사와 인수인계를 연결하는 방법: Tarkenil QC](/micro-saas/tarkenil-qc-shift-handoff-first-piece-check/)
- [Tarkenil QC 기존 활용 사례](/micro-saas/tarkenil-qc-incoming-lot-nonconformance/)
