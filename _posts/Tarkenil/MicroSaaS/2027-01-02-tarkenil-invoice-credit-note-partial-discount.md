---
title: "[Micro SaaS] 납품 취소와 부분 환불 기록을 크레디트 노트로 정리하기: Tarkenil Invoice"
excerpt: "기존 청구 내역을 보존하면서 감액 근거와 실제 정산액을 관리하는 방법입니다."
description: "기존 청구 내역을 보존하면서 감액 근거와 실제 정산액을 관리하는 방법입니다."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Invoice"
  - "크레디트 노트"
  - "감액"
  - "정산"
toc: true
toc_sticky: true
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
permalink: /micro-saas/tarkenil-invoice-credit-note-partial-discount/
---

## 청구서를 보낸 뒤 일부 품목이 취소되었다면?

발행한 청구서에서 품목을 삭제하고 새로 저장하면 어떤 금액이 청구되었고 왜 바뀌었는지 뒤늦게 이해하기 어려워질 수 있습니다. 특히 이미 고객에게 송부된 문서라면 원래 버전과 수정 버전이 따로 남습니다. 감액 사유와 원본의 연결을 별도 문서로 관리하는 편이 업무를 투명하게 합니다.

![Tarkenil Invoice 업무 활용 흐름: Original invoice → Credit note → Adjusted balance (설명용 개념도)](/assets/images/micro-saas/20270102/tarkenil-invoice-credit-note-partial-discount.svg)

*업무 흐름 개념도 (실제 제품 화면 아님)*

## 크레디트 노트와 환불은 어떻게 다를까?

Tarkenil Invoice는 견적서와 인보이스 외에 크레디트 노트 관련 문서 작성 기능을 제품 목록에서 안내합니다. 크레디트 노트는 이미 청구한 금액을 감액하는 기록으로 활용할 수 있지만, 문서를 작성했다고 실제 은행 송금이나 카드 환불이 이루어지는 것은 아닙니다.

## 1. 원래 거래와 감액 금액을 구분합니다

가상의 공급 거래를 예로 들겠습니다.

| 항목 | 계산 | 금액 |
|---|---|---:|
| 원래 청구액 | 20개 × 25,000원 | 500,000원 |
| 취소 품목 | 3개 × 25,000원 | 75,000원 |
| 조정 후 청구액 | 500,000 - 75,000 | 425,000원 |
| 실제 입금액 | | 400,000원 |
| 남은 잔액 | 425,000 - 400,000 | 25,000원 |

예시에는 세금과 기타 비용을 포함하지 않았습니다. 실제 세금 처리 및 문서 형식은 관할 지역과 발행 당시 조건을 확인하십시오.

## 2. 문서 변경과 실제 입금 내역을 기록합니다

1. 최초 인보이스 번호, 발행일, 거래처 및 금액을 확인합니다.
2. 취소된 수량과 단가, 반환 또는 감액 사유, 날짜를 정리합니다.
3. Tarkenil Invoice 공식 사이트에서 크레디트 노트 작성 기능을 이용해 원래 거래와 관련된 조정 정보를 기록합니다.
4. 합계와 수량을 계산한 뒤 거래처에 해당 내용과 조정 후 잔액을 안내합니다.
5. 은행 또는 결제 서비스의 내역을 대조하여 금액을 실제로 반환했는지, 다음 청구에 상계할 것인지 분리해 기록합니다.

## 3. 월말에 원본과 정산 금액을 맞춥니다

거래처마다 원본 청구액, 감액, 기입금, 미수금의 관계를 확인하세요. 고객이 이미 500,000원을 납부했다면 75,000원 감액 뒤에는 오히려 반환 또는 별도 정산할 금액이 생길 수 있습니다. 중복 환불을 방지하려면 실제 지급 기록을 확인하는 것이 필수입니다.

실제 신뢰도를 평가할 지표는 원본 문서를 찾는 시간과 미해결 정산 차이 건수입니다. 원래 문서의 내용과 사후 변경 내용을 명확히 보관하면 거래처와의 협의가 수월해집니다.

**[Tarkenil Invoice에서 정산 문서 관리하기](https://invoice.tarkenil.com/)** · [공식 제품 목록](https://tarkenil.com/pages/software-products)

## 관련 활용 글

- [[Micro SaaS] 견적서에 작업 범위와 추가 비용을 명확하게 쓰는 법: Tarkenil Invoice](/micro-saas/tarkenil-invoice-quote-scope-approval/)
- [[Micro SaaS] 고객별 미수금을 주간 단위로 점검하는 방법: Tarkenil Invoice](/micro-saas/tarkenil-invoice-overdue-balance-aging-review/)
- [Tarkenil Invoice 기존 활용 사례](/micro-saas/tarkenil-invoice-project-milestone-billing/)
