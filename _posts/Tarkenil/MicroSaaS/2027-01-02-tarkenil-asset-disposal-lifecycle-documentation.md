---
title: "[Micro SaaS] 장비 교체·폐기 시 자산 이력을 보존하는 관리 방법: Tarkenil Asset"
excerpt: "구매, 사용, 유지보수, 교체와 처분 단계를 연결하는 자산 생애주기 기록의 실전 예시."
description: "구매, 사용, 유지보수, 교체와 처분 단계를 연결하는 자산 생애주기 기록의 실전 예시."
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil Asset"
  - "자산 생애주기"
  - "장비 교체"
toc: true
toc_sticky: true
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
permalink: /micro-saas/tarkenil-asset-disposal-lifecycle-documentation/
---

## 새 장비로 교체한 뒤 이전 장비의 정보를 지우고 있나요?

오래 사용한 장비를 교체하면서 기존 행을 삭제하면 구매·수리·보증 이력까지 사라져 버립니다. 다음 구매 의사결정에서는 얼마나 자주 고장이 났는지, 어떤 구성이 적합했는지 확인할 수 없게 됩니다.

![Tarkenil Asset 업무 활용 흐름: Asset history → Replacement review → Retired record (설명용 개념도)](/assets/images/micro-saas/20270102/tarkenil-asset-disposal-lifecycle-documentation.svg)

*업무 흐름 개념도 (실제 제품 화면 아님)*

## 장비의 생애주기를 상태로 관리합니다

Tarkenil Asset과 관련된 활용 예시로, 장비의 등록부터 처분까지 이어지는 기록 구조를 만들어 봅니다. 현재 공식 제품 목록에는 Asset 기능이 확인되지 않으므로 아래는 별도 자산 관리 도구 또는 스프레드시트에서도 사용할 수 있는 일반 업무 절차입니다.

| 상태 | 필요한 기록 |
|---|---|
| 등록 | 자산 ID, 구매일, 모델, 취득 단가 |
| 사용 중 | 담당자, 설치 위치, 주요 작업 |
| 수리 중 | 고장 내용, 점검·수리 비용 |
| 교체 검토 | 예상 추가 비용, 사용상의 문제 |
| 처분 완료 | 처분일, 방식, 인계 자료 |

## 1. 이전 기록과 신규 장비를 분리합니다

기존 자산 ID는 그대로 유지하고 새로운 장비에는 새 ID를 부여합니다. 교체가 발생하면 두 ID를 관계 항목으로 연결합니다. 성능이나 장비 상태를 비교할 수 있도록 사용 기간과 실제 수리 비용을 보존합니다.

## 2. 단순 비교표로 교체 여부를 검토합니다

가상의 장비 A에서 1년간 수리비 30만원이 발생하고 다음 수리비 견적이 25만원, 새 장비 구매 견적이 120만원이라고 가정해 봅시다. 이미 지출한 30만원은 미래 구매의 직접적인 비용이 아니지만 고장 빈도를 분석하는 근거가 됩니다. 다음 12개월 예상 수리비, 가동 중단 시간, 새 장비의 설치 비용과 기대 사용 기간을 함께 비교하여 결정합니다.

## 3. 처분 후에도 이력을 남깁니다

장부상 상태를 처분 완료로 변경하고 더 이상 활성 자산 검색에 포함되지 않도록 분리합니다. 데이터 저장 장치라면 실제 처분 전에 조직이 정한 데이터 삭제 절차와 잔존 여부 확인을 따릅니다. 매각·처분·회계 처리는 해당 조직의 기록 및 승인 절차를 활용합니다.

**[Tarkenil 공식 제품 목록](https://tarkenil.com/pages/software-products)** · [자산 관리 도구 관련 문의](https://tarkenil.com/pages/contact)

## 관련 활용 글

- [[Micro SaaS] 장비별 점검 이력을 정리하는 자산 관리대장 만들기: Tarkenil Asset 활용 사례](/micro-saas/tarkenil-asset-equipment-maintenance-register/)
- [[Micro SaaS] 분기별 실물 자산 실사와 장부 대조: 누락 장비 찾는 절차: Tarkenil Asset](/micro-saas/tarkenil-asset-physical-inventory-reconciliation/)
- [Tarkenil Asset 기존 활용 사례](/micro-saas/tarkenil-asset-equipment-loan-return-log/)
