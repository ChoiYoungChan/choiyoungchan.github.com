---
layout: single
lang: ko
locale: ko-KR
title: "[Micro SaaS] 검사 기준이 누락된 제품을 HOLD로 처리하는 방법: Tarkenil QC"
excerpt: "기준 미정 상태에서 묵시적으로 합격 처리되는 문제를 방지하는 검사 절차"
description: "기준 미정 상태에서 묵시적으로 합격 처리되는 문제를 방지하는 검사 절차"
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil QC"
  - "HOLD"
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "목차"
date: 2027-01-02
last_modified_at: 2027-01-02 15:00:00 +0900
permalink: /micro-saas/tarkenil-qc-hold-missing-inspection-criteria/
---

## 현장에서 발생하는 문제

측정값이 정상처럼 보이더라도 합의된 허용오차가 입력되지 않았다면 합격 여부를 판정할 근거가 없다. 검사 담당자가 이전 제품의 기억이나 임의 기준으로 그 공백을 메우면 서로 다른 설계 버전에 잘못된 판정이 적용될 수 있다.

## Tarkenil으로 접근하기

Tarkenil QC는 사용자 지정 체크리스트, 단위, 허용범위 및 판정 기준을 적용한다. 공식 설명에 따르면 기준 누락은 조용히 PASS 처리되지 않고 HOLD로 표시된다. HOLD 자체가 출하 승인이나 근본 원인 처리를 대신하지는 않는다.

![실무 흐름: 기준 누락 → 측정 기록 → HOLD 유지 → 승인 기준 확인](/assets/images/editorial/tarkenil-qc-hold-missing-inspection-criteria-ko-workflow.svg)

## 구체적인 작업 순서

### 1. 준비와 요구사항

검사 계획에서 필수 측정 항목과 적용 도면 버전, 단위, 합격 범위를 확인한다. 모르는 기준은 임의 입력하지 않으며 미확정 항목의 담당자를 기록한다.

### 2. 도구 설정과 작업

QC에서 실제 측정과 관찰값을 기록한다. 누락된 판정 기준이 있으면 HOLD를 확인하고 누락 항목 및 이유를 보고서와 별도로 담당자에게 전달한다.

### 3. 결과 검사와 적용

최신 승인 자료로 기준을 확정한 뒤 결과와 일치 여부를 다시 검토한다. 이미 확정된 보고서를 변경해야 하면 새로운 버전 또는 리비전을 만든 뒤 출하 담당자가 별도로 결정한다.

## 가상의 실무 사례

가상 사례: 조립품 A의 조임 토크 측정값은 4.2 N·m이고 도면에는 허용범위가 누락되었다고 가정한다. 해당 값만으로 PASS를 선언하지 않고 HOLD를 유지한다. 책임자가 확인한 최신 기준이 4.0~4.4 N·m라면 그 기준과 다른 검사 조건을 대조한다. 이 숫자는 가상 교육 예시이며 실제 안전한 토크 권고가 아니다.

## 최종 검토 체크리스트

- 도면·작업표준 버전과 단위를 확인
- HOLD는 규격 불일치 또는 PASS와 동일하지 않음
- 기준 확정과 출하 승인을 별도 업무로 관리

## 결론

판정 근거가 없는 기록을 합격으로 바꾸지 않는 것이 현장 품질 보고의 기본이다.

**[공식 제품 페이지에서 기능 확인하기: Tarkenil QC](https://qc.tarkenil.com/)**
