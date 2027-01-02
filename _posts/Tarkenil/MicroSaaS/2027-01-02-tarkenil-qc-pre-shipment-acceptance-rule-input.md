---
layout: single
lang: ko
locale: ko-KR
title: "[Micro SaaS] 출하 샘플링 검사에서 계약상 합격·불합격 기준 명시하기: Tarkenil QC"
excerpt: "샘플 수와 고객사가 정한 Ac/Re를 입력하여 출하 전 판정 흐름을 정리하는 방법"
description: "샘플 수와 고객사가 정한 Ac/Re를 입력하여 출하 전 판정 흐름을 정리하는 방법"
categories:
  - "Micro SaaS"
tags:
  - "Tarkenil QC"
  - "Sampling"
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "목차"
date: 2027-01-02
last_modified_at: 2027-01-02 15:00:00 +0900
permalink: /micro-saas/tarkenil-qc-pre-shipment-acceptance-rule-input/
---

## 현장에서 발생하는 문제

대량 출하 전 검사에서 '불량이 몇 개까지 허용되는가?'에 대한 기준이 검사자마다 다르면 동일한 제품도 다른 판정을 받을 수 있다. 고객이 지정한 검사 계약과 표본 크기, 결함 등급별 판정 수를 현장에서 쉽게 확인해야 한다.

## Tarkenil으로 접근하기

Tarkenil QC는 스마트폰에서 검사 항목, 측정 값, 결함, 사진을 기록하고 사용자가 정한 표본 크기와 Ac/Re를 적용한다. AQL 표를 찾아 자동으로 기준을 정하는 도구가 아니므로 검사 계획은 계약·해당 기준·검사 책임자가 직접 확인한다.

![실무 흐름: 계약 검사 기준 → 표본 80개 → Major 2 = Re2 → 판정 보고서](/assets/images/editorial/tarkenil-qc-pre-shipment-acceptance-rule-input-ko-workflow.svg)

## 구체적인 작업 순서

### 1. 준비와 요구사항

고객과 합의한 표본 선정 방식 및 Critical·Major·Minor 등급을 확인한다. 계약이나 적절한 기준표로 확정한 샘플 수와 각 Ac/Re를 기록한다.

### 2. 도구 설정과 작업

QC에서 검사 체크리스트와 사용자 결정 기준을 입력한다. 검사 대상 단위를 추적할 수 있게 기록하고 실제 표본에서 관찰된 결함을 해당 등급에 따라 입력한다.

### 3. 결과 검사와 적용

계측 완료 후 판정과 보고서를 확인한다. 어느 등급이 기준을 넘었는지, 표본 수가 맞는지 검토하고 부적합품 처리는 조직의 별도 출하 절차에 따른다.

## 가상의 실무 사례

가상의 고객 지정 검사 계획: 로트 1,000개 중 80개, Critical Ac0/Re1, Major Ac1/Re2, Minor Ac3/Re4. 관찰한 수가 Critical 0, Major 2, Minor 1이면 Major의 Re2에 도달하므로 불합격이다. 예시 숫자는 ISO 또는 AQL 표에서 인용한 값이 아니다.

## 최종 검토 체크리스트

- 샘플 수·Ac/Re가 승인된 계획과 같은지 확인
- 결함 등급 판단은 이미지와 검사 기준으로 검토
- 판정 결과는 인증서 또는 제품의 무결함 보장이 아님

## 결론

샘플 검사 판단을 일관되게 만들려면 결함 수와 함께 합의한 기준을 보고서에 남겨야 한다.

**[공식 제품 페이지에서 기능 확인하기: Tarkenil QC](https://qc.tarkenil.com/)**
