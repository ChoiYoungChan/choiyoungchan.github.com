---
title: "[Micro SaaS] 분기별 실물 자산 실사와 장부 대조: 누락 장비 찾는 절차: Tarkenil Asset"
excerpt: "자산 ID를 기준으로 실물과 기록을 대조하고 차이를 조사하는 자산 실사 워크플로."
description: "자산 ID를 기준으로 실물과 기록을 대조하고 차이를 조사하는 자산 실사 워크플로."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Asset"
  - "실물 자산"
  - "자산 실사"
toc: true
toc_sticky: true
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
permalink: /micro-saas/tarkenil-asset-physical-inventory-reconciliation/
---

## 장부에 있는 장비가 실제로 어디에 있나요?

자산 수가 늘면 시스템에 등록된 위치와 실제 보관 장소가 달라질 수 있습니다. 실사에서 장비가 발견되지 않는다고 곧바로 분실로 처리하면 대여, 이동, 수리 중인 장비가 잘못 폐기 기록에 올라갈 수도 있습니다.

![Tarkenil Asset 업무 활용 흐름: Register → Physical count → Reconcile gaps (설명용 개념도)](/assets/images/micro-saas/20270102/tarkenil-asset-physical-inventory-reconciliation.svg)

*업무 흐름 개념도 (실제 제품 화면 아님)*

## 식별번호를 기준으로 차이를 찾습니다

Tarkenil Asset에 관한 업무 활용 예시입니다. 현재 공식 제품 목록에서 Asset의 기능이나 이용 가능 여부가 확인되지 않았으므로 실제 도구가 제공하는 입력과 보고 항목을 확인한 뒤 적용하세요. 스프레드시트로도 동일한 실사 절차를 수행할 수 있습니다.

| 자산 ID | 장부 위치 | 확인 위치 | 판정 |
|---|---|---|---|
| PC-013 | 사무실 A | 사무실 A | 일치 |
| CAM-005 | 창고 | 스튜디오 | 위치 차이 |
| MTR-009 | 실험실 | 미확인 | 조사 필요 |

가상의 기록입니다. 위치 차이와 미발견 상태는 원인을 조사할 대상으로 분리합니다.

## 1. 기준 시점과 목록을 고정합니다

실사일 기준으로 자산 ID·설명·장부 위치·상태를 추출합니다. 조사 범위를 분명하게 하고 새로 추가된 장비는 별도 기록해 실사 중 목록이 계속 바뀌지 않도록 합니다. 실물을 확인할 때 장비의 고유 식별번호를 기록하고 중복은 제외합니다.

## 2. 불일치를 분류하고 조사합니다

1. 등록되어 있고 실물도 확인됨: 일치 여부 기록.
2. 등록은 있지만 실물이 미확인: 이동·수리·대여 기록 확인.
3. 실물은 있으나 등록이 없음: 구매 자료와 중복 여부 검토.
4. 위치가 다름: 확인된 장소와 이동 이력 갱신.

예를 들어 예정 장비 80대 중 72대가 확인되고 8대가 조사 대상이면 1차 확인율은 90%입니다. 이후 6대가 수리·이동 기록에서 확인된다면 2대가 남은 조사 대상입니다. 지표와 실제 분실 건수를 구분합니다.

## 3. 결과를 확정하고 다음 실사를 준비합니다

조사 결과와 실제 수정 내용을 자산별로 남겨 다음 실사에 반영합니다. 회계상 자산 가치나 처분 여부는 실물 확인과는 별도의 기준으로 처리해야 합니다.

**[Tarkenil 소프트웨어 제품 확인](https://tarkenil.com/pages/software-products)** · [자산 관리 문의](https://tarkenil.com/pages/contact)

## 관련 활용 글

- [[Micro SaaS] 장비별 점검 이력을 정리하는 자산 관리대장 만들기: Tarkenil Asset 활용 사례](/micro-saas/tarkenil-asset-equipment-maintenance-register/)
- [[Micro SaaS] 장비 교체·폐기 시 자산 이력을 보존하는 관리 방법: Tarkenil Asset](/micro-saas/tarkenil-asset-disposal-lifecycle-documentation/)
- [Tarkenil Asset 기존 활용 사례](/micro-saas/tarkenil-asset-equipment-loan-return-log/)
