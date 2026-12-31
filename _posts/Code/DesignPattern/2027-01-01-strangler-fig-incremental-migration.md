---
title: "[Design Pattern] Strangler Fig Pattern: 기존 서비스를 유지하며 점진적으로 교체하기"
excerpt: "기존 기능을 대체 서비스로 단계적으로 이전할 때 라우팅, 데이터 정합성, 검증 및 롤백을 설계하는 방법입니다."
categories:
  - Design Pattern
tags:
  - Design Pattern
  - Strangler Fig
  - Migration
  - Architecture
  - Deployment
toc: true
toc_sticky: true
date: 2027-01-01 00:48:17 +0900
last_modified_at: 2027-01-01 00:48:17 +0900
permalink: /design-pattern/strangler-fig-incremental-migration/
---

## 기존 시스템을 새 코드로 한 번에 바꾸는 것이 항상 좋은가?

수년간 운영된 서비스의 코드 구조를 개선해야 하지만 사용자의 기능은 계속 제공해야 한다고 가정하자. 전체 시스템을 한 번에 교체하면 앱, 데이터베이스, 인증 및 외부 연동의 차이가 언제 발견될지 예측하기 어렵다. Strangler Fig는 기능 경계를 나누어 작은 범위부터 새로운 구성 요소로 이전하는 설계 방식이다.

목표는 새로운 시스템을 계속 덧붙이는 것이 아니라 기존 시스템의 책임을 단계적으로 줄이고 필요 없어진 경로를 검증 후 제거하는 것이다.

## 1. 요청 라우팅으로 작은 범위를 교체한다

```text
사용자 -> Router
          ├─ /legacy/... -> 기존 서비스
          └─ /reports/... -> 신규 보고서 서비스
```

첫 번째 대상은 다른 기능의 의존이 비교적 적고, 읽기 전용처럼 데이터 변경 위험이 낮은 작업을 선택할 수 있다. 기존 공개 URL은 유지하며 Router 내부에서 대상 구현으로 연결한다.

가상 라우팅 의사코드:

```python
def route(request, flags):
    if request.method == "GET" and request.path.startswith("/reports/"):
        if flags["new_reports"]:
            return new_report_service(request)
    return legacy_service(request)
```

실제 서비스에서는 경로 정규화, 인증 및 권한 검증, 내부 네트워크 제한과 오류 응답의 일치 여부를 확인한다. feature flag는 동작 변경의 범위를 조절하는 도구이지 권한 우회 수단이 아니다.

## 2. 데이터의 소유권을 결정한다

새 조회 서비스가 원본 DB와 같은 데이터를 사용할지 복제본을 사용할지 정한다. 두 서비스가 동일한 업무 상태를 독립적으로 변경할 경우 불일치가 발생할 수 있다.

쓰기 기능을 이전할 때는 어느 서비스가 권위 있는 원본 데이터에 쓰는지 명확히 하고, 전환 기간의 이벤트 전달·스키마 호환 정책을 설계한다. 단순 dual write는 중간 실패와 재시도 시 정합성 문제가 생길 수 있으므로 가능하면 하나의 쓰기 경로를 유지한다.

## 3. 검증과 롤백

| 단계 | 확인 사항 |
| --- | --- |
| 이전 전 | 기존 기능의 대표 요청과 실제 응답 확보 |
| 비교 | 동일 입력에 구·신 응답의 핵심 필드 대조 |
| 전환 | 제한된 기능 또는 대상 범위에서 신규 경로 적용 |
| 관찰 | 오류율, 지연, 데이터 불일치와 지원 문의 |
| 종료 | 이전 구현 호출이 더는 필요한지 확인 |

Shadow traffic으로 신규 조회 구현을 비교할 수 있지만 결제나 발송 같은 부작용을 일으키는 요청을 양쪽에서 실제 실행해서는 안 된다. 쓰기 기능은 별도 테스트 데이터나 side-effect 없는 비교 모드를 사용한다.

데이터 변경이 전환 이후에 발생한 경우 단순히 flag를 되돌리는 것으로 롤백이 끝나지 않을 수 있다. 이전 구현이 신규 데이터 형식과 호환되는지도 검증한다.

## 4. 언제 적절하지 않은가?

작은 애플리케이션에서 기능과 사용자 데이터가 적고 호환성 검증이 간단하다면 한 번의 교체가 더 경제적일 수 있다. 반대로 경계 정의가 지나치게 잘게 쪼개지면 라우터, 네트워크 및 운영 복잡도가 늘어난다. 점진적 이전의 종료 조건과 각 모듈의 책임을 명확히 정의한다.

## 참고 자료

- [Martin Fowler: Strangler Fig Application](https://martinfowler.com/bliki/StranglerFigApplication.html)
- [Microsoft Azure Architecture Center: Strangler Fig pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig)
