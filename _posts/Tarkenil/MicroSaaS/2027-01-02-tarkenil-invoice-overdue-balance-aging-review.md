---
title: "[Micro SaaS] 고객별 미수금을 주간 단위로 점검하는 방법: Tarkenil Invoice"
excerpt: "미수금의 규모와 경과일을 확인해 정산 확인 순서를 잡는 업무 흐름입니다."
description: "미수금의 규모와 경과일을 확인해 정산 확인 순서를 잡는 업무 흐름입니다."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Invoice"
  - "미수금"
  - "현금흐름"
  - "입금 확인"
toc: true
toc_sticky: true
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
permalink: /micro-saas/tarkenil-invoice-overdue-balance-aging-review/
---

## 매출은 늘었는데 계좌 잔액은 왜 그대로일까?

청구서를 발행한 금액은 은행에 입금된 금액과 다릅니다. 거래처가 10곳 정도만 되어도 각 인보이스의 결제 기한을 메일함에서 하나씩 찾기 어렵습니다. 주마다 고객별 미수금을 확인하고 결제 상태를 대조하는 짧은 습관을 만들면 예상 현금흐름을 현실적으로 파악할 수 있습니다.

![Tarkenil Invoice 업무 활용 흐름: Outstanding balance → Due date aging → Reconcile payment (설명용 개념도)](/assets/images/micro-saas/20270102/tarkenil-invoice-overdue-balance-aging-review.svg)

*업무 흐름 개념도 (실제 제품 화면 아님)*

## 고객별 미수금 확인

Tarkenil Invoice는 인보이스, 견적서 및 크레디트 노트를 브라우저에서 작성하고 고객별 미수금 금액을 확인할 수 있는 서비스입니다. 여기서는 제품의 고객별 잔액 정보와 별도 결제 기록을 함께 이용하는 업무 흐름을 설명합니다. 특정 자동 독촉 기능이 있다는 의미는 아닙니다.

## 1. 확인일과 우선순위를 정합니다

1월 25일이 확인일인 가상의 사례입니다.

| 고객 | 결제 기한 | 남은 금액 | 경과일 |
|---|---|---:|---:|
| A | 1/10 | 350,000원 | 15일 |
| B | 1/20 | 120,000원 | 5일 |
| C | 2/5 | 480,000원 | 미도래 |

총 미수금은 950,000원, 기한 경과 미수금은 470,000원입니다. 기한 경과 비율은 470,000 ÷ 950,000 ≈ 49.5%입니다. 이 비율을 같은 기준일에 꾸준히 계산하면 단순 총액 증가와 결제 지연을 구분할 수 있습니다.

## 2. 매주 15분의 확인 순서를 만듭니다

1. 공식 사이트에서 해당 고객의 미수금과 발행한 인보이스를 확인합니다.
2. 은행·결제 서비스의 실제 입금액 및 결제 레퍼런스를 대조합니다.
3. 결제 기한과 조정 후 남은 잔액을 바탕으로 기한 미도래·1~30일 경과·31일 이상 경과 등의 구간을 별도 표에 나눕니다.
4. 기한이 지났고 금액이 큰 건부터 송금 내역이 누락됐는지 확인합니다. 확인된 자료로 거래처에 정중하게 결제 상태를 문의할 수 있습니다.
5. 다음 확인일과 분쟁·추가 협의 사항을 기록합니다.

## 3. 숫자의 의미를 잘 구분합니다

미래 결제 기한의 미수금은 곧바로 연체를 의미하지 않습니다. 지급 조건이 변경되었거나 분할 지급에 합의한 경우 해당 조건부터 확인하세요. 환율이 서로 다른 금액은 단순 합계하지 않고 통화를 구분합니다. 정산 확인의 목적은 고객에게 무조건 독촉하는 것이 아니라 실제 입금과 기대 현금흐름의 차이를 파악하는 것입니다.

**[Tarkenil Invoice에서 고객별 잔액 확인하기](https://invoice.tarkenil.com/)** · [공식 제품 목록](https://tarkenil.com/pages/software-products)

## 관련 활용 글

- [[Micro SaaS] 견적서에 작업 범위와 추가 비용을 명확하게 쓰는 법: Tarkenil Invoice](/micro-saas/tarkenil-invoice-quote-scope-approval/)
- [[Micro SaaS] 납품 취소와 부분 환불 기록을 크레디트 노트로 정리하기: Tarkenil Invoice](/micro-saas/tarkenil-invoice-credit-note-partial-discount/)
- [Tarkenil Invoice 기존 활용 사례](/micro-saas/tarkenil-invoice-project-milestone-billing/)
