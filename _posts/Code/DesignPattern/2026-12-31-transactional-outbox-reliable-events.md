---
title: "[Design Pattern] Transactional Outbox: 데이터베이스 커밋과 메시지 발행 불일치 해결"
excerpt: "업무 데이터와 이벤트의 원자적 저장, 장애 시 재처리, at-least-once 전달 및 멱등 소비자 설계를 설명합니다."
categories:
  - Design Pattern
tags:
  - Design Pattern
  - Transactional Outbox
  - Database
  - Event Driven
  - Idempotency
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2026-12-31
permalink: /design-pattern/transactional-outbox-reliable-events/
---

## 주문은 저장됐는데 이벤트가 발행되지 않았다면?

주문 서비스가 데이터베이스에 주문을 저장한 뒤 메시지 브로커에 OrderCreated 이벤트를 발행한다고 가정하자. 두 작업이 독립적이면 사이에 장애가 발생할 수 있다.

- DB 커밋 성공, 메시지 발행 실패: 주문은 존재하지만 후속 처리가 시작되지 않는다.
- 메시지 발행 성공, DB 커밋 실패: 존재하지 않는 주문의 이벤트를 다른 서비스가 처리할 수 있다.

Transactional Outbox는 업무 데이터와 발행할 이벤트를 같은 DB 트랜잭션으로 저장하는 패턴이다. 외부 브로커에 대한 발행은 별도 relay가 담당한다.

## 1. 데이터 모델

```sql
CREATE TABLE orders (
    id TEXT PRIMARY KEY,
    amount INTEGER NOT NULL
);

CREATE TABLE outbox (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    payload TEXT NOT NULL,
    published_at TIMESTAMP NULL
);
```

업무 레코드와 outbox 행을 동일한 트랜잭션으로 생성한다.

```sql
BEGIN;

INSERT INTO orders(id, amount) VALUES ('o-001', 25000);
INSERT INTO outbox(event_id, event_type, aggregate_id, payload)
VALUES ('e-001', 'OrderCreated', 'o-001', '{"amount":25000}');

COMMIT;
```

프로덕션 코드에서는 값에 파라미터 바인딩을 사용하고 동일한 업무 요청 재시도 시 하나의 주문만 생성되도록 고유 키 정책을 구성한다.

## 2. Relay 작업의 실패 시나리오

Outbox publisher는 아직 발행되지 않은 이벤트를 읽고 브로커에 전달한다. 발행 성공 응답을 확인한 뒤 published_at을 갱신한다.

여기에도 발행은 성공했지만 상태 갱신 전에 프로세스가 종료되는 시점이 있다. 다음 실행에서 같은 event_id를 재발행할 수 있다. Outbox가 메시지의 exactly-once 처리까지 자동으로 보장하는 것은 아니다.

다수 relay를 실행할 때는 행 잠금, claim/lease 등 DB에 맞는 작업 선점 정책을 사용한다. 예를 들어 PostgreSQL은 SELECT FOR UPDATE SKIP LOCKED를 지원한다. 장시간 네트워크 호출 동안 큰 트랜잭션을 잡지 않도록 설계하며, lease를 쓰는 경우 만료와 재처리 규칙이 필요하다.

## 3. 소비자의 중복 처리 방지

소비자는 처리한 event_id를 고유 키로 저장할 수 있다.

```sql
CREATE TABLE processed_events (
    event_id TEXT PRIMARY KEY
);
```

PostgreSQL 예시에서 소비자 트랜잭션은 INSERT INTO processed_events ... ON CONFLICT DO NOTHING RETURNING event_id로 이벤트를 처음 처리하는지 확인한다. 새 행이 생겼을 때만 같은 트랜잭션 안에서 업무 상태를 갱신하고 커밋한다. 상태 갱신이 실패하면 processed_events 삽입도 롤백되어 재시도할 수 있다.

외부 결제, 이메일처럼 같은 DB 트랜잭션이 적용되지 않는 부작용에는 수신 시스템의 멱등 키 또는 별도의 상태 머신을 사용해야 한다.

## 4. 검증 시나리오

| 실패 위치 | 기대 결과 |
| --- | --- |
| 주문 삽입 직후 예외 | 주문과 outbox 모두 없음 |
| 커밋 직후 relay 중단 | outbox 행 남음, 재시작 후 처리 |
| 브로커 수신 후 상태 갱신 실패 | 동일 event_id 재시도 가능 |
| 소비자 업무 갱신 실패 | 소비자 기록과 업무 상태 함께 롤백 |

실제 테스트에서는 각 장애 지점에 예외를 주입하고 레코드 수와 이벤트 ID를 검사한다. 재시도 횟수, 최장 미발행 이벤트 나이, 소비 지연, 중복 수신 비율을 지표로 기록한다. 삭제 및 보존 정책도 필요하다.

## 5. 언제 사용할까?

별도의 서비스나 메시지 브로커에 업무 변경을 전달해야 하고 누락이 문제인 경우 유용하다. 단일 DB 내부 CRUD만 필요하다면 일반 트랜잭션으로 충분할 수 있다. 이벤트 순서가 중요한 경우 aggregate별 sequence 또는 이에 맞는 브로커 파티션 정책을 추가로 정의한다.

## 참고 자료

- [AWS Prescriptive Guidance: Transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
- [PostgreSQL SELECT와 SKIP LOCKED](https://www.postgresql.org/docs/current/sql-select.html)
