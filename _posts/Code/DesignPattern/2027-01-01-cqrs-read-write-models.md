---
title: "[Design Pattern] CQRS: 읽기와 쓰기 모델을 분리해야 하는 이유와 비용"
excerpt: "Command Query Responsibility Segregation의 읽기·쓰기 계약, projection, 지연 일관성 및 단순 CRUD와의 선택 기준입니다."
categories:
  - Design Pattern
tags:
  - Design Pattern
  - CQRS
  - Event Driven
  - Architecture
  - Database
toc: true
toc_sticky: true
date: 2027-01-01 01:22:32 +0900
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /design-pattern/cqrs-read-write-models/
---

## 조회 화면과 데이터 갱신은 같은 책임이 아니다

주문 데이터를 저장할 때는 중복 주문 및 재고 제약을 검사해야 하지만, 영업 대시보드를 읽을 때는 날짜별 주문 합계와 거래처별 상태를 빠르게 보여주는 것이 중요하다. 두 과정에서 필요한 자료 구조가 다를 수 있다.

CQRS는 상태를 변경하는 Command와 상태를 조회하는 Query의 논리적인 모델을 분리하는 방식이다. 반드시 두 개의 데이터베이스나 Event Sourcing을 사용해야 하는 것은 아니다.

## 1. 단일 DB에서도 모델을 분리할 수 있다

```text
Command API -> 업무 규칙/검증 -> orders 테이블
Query API   -> 조회 전용 모델 -> orders 및 집계 데이터
```

다음은 Python 인터페이스의 형태를 보여주는 예시다.

```python
class OrderCommands:
    def __init__(self, store):
        self.store = store

    def place(self, order_id: str, amount: int):
        if amount <= 0:
            raise ValueError("positive amount required")
        self.store.insert_order(order_id, amount)

class OrderQueries:
    def __init__(self, read_model):
        self.read_model = read_model

    def daily_summary(self, day: str):
        return self.read_model.find_daily_summary(day)
```

Command는 업무 상태를 변경하고, Query는 상태를 읽는다. 실제 서비스에서는 DB의 unique constraint와 트랜잭션으로 식별자 중복 및 재고·상태 불변식을 보호해야 한다. 조회 모델의 사용 편의가 쓰기 정책을 결정하지 않도록 분리한다.

## 2. Projection과 지연 일관성

대규모 조회가 업무 테이블의 쓰기 성능을 저하시킨다면 읽기에 적합한 projection을 별도로 유지할 수 있다. 예를 들어 주문 상태 변경 이벤트를 받아 날짜별 합계 테이블을 갱신하는 구성이다.

```text
orders transaction -> durable event/outbox
                     -> projection updater
                     -> daily_summary read model
```

이 경우 주문 생성 직후 조회 화면이 아직 갱신되지 않을 수 있다. Read-your-writes가 필요한 기능에는 권위 있는 쓰기 모델에서 결과를 직접 보거나 projection 완료를 확인하는 별도 설계가 필요하다.

## 3. 중복 및 재처리

Projection handler는 같은 이벤트를 두 번 받더라도 합계를 두 번 증가시키지 않아야 한다. 이벤트 ID 기반 처리 기록과 원자적 갱신을 사용하거나, 원본 상태에서 projection을 재생성할 수 있도록 설계한다.

네트워크 분리, 늦게 도착한 이벤트, 순서 역전, 스키마 변경을 다루게 되면 운영 부담이 추가된다. 읽기 DB를 별도로 늘리기 전에 인덱스, 필요한 열 조회, 쿼리 집계 비용을 점검한다.

## 4. 선택 기준

| 단순 CRUD가 적합 | CQRS가 유용할 수 있음 |
| --- | --- |
| 소규모 서비스 | 읽기와 쓰기의 부하·구조가 크게 다름 |
| 동일 모델로 충분 | 여러 화면의 비정규화 조회 필요 |
| 즉시 일관성 중요 | 일부 조회의 지연 허용 가능 |

검증 시 Command 처리량, 조회 지연, projection lag, 재처리 결과, 장애 복구 시간을 함께 측정한다. 패턴 적용이 실제 비용 감소나 개발 명확성으로 이어지는지 확인한다.



![CQRS projection — 쓰기 + outbox — ID 중복 검사 — 합계 갱신](/assets/images/editorial/cqrs-read-write-models-deep-dive.svg)

*CQRS projection 개념도 (설명용).* 

## 5. 이벤트가 두 번 전달될 때 합계가 틀리지 않는 구현

주문 100원, 200원의 이벤트가 전달되고 첫 이벤트가 재시도되면 대시보드가 400원이 되어서는 안 된다. SQLite로 읽기 projection의 멱등 처리를 재현한다.

~~~python
import sqlite3
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE handled(event_id TEXT PRIMARY KEY);
CREATE TABLE daily(day TEXT PRIMARY KEY, total INTEGER NOT NULL);
""")
def apply(event_id, day, amount):
    with db:
        row = db.execute("INSERT OR IGNORE INTO handled VALUES (?)",
                         (event_id,))
        if row.rowcount == 0:
            return False
        db.execute("""INSERT INTO daily VALUES (?, ?)
            ON CONFLICT(day) DO UPDATE SET total=total+excluded.total""",
                   (day, amount))
        return True

assert apply("e1", "2027-01-01", 100)
assert apply("e2", "2027-01-01", 200)
assert not apply("e1", "2027-01-01", 100)
assert db.execute("SELECT total FROM daily").fetchone() == (300,)
db.close()
~~~

이 실습에서 handled 기록과 daily의 변경은 한 트랜잭션이다. 합계 갱신이 실패하면 처리 기록도 롤백되어야 다음 재처리가 가능하다. 다만 이벤트 ID가 동일한데 payload가 다를 경우 단순 무시하면 데이터 결함이 숨겨진다. 실서비스에는 이벤트 버전 및 payload 해시를 대조하고 별도 오류를 기록한다.

## 6. 읽기 모델 재구축 계획

이벤트 발생 시각과 projection 처리 시각의 차이를 lag라고 할 때, 30초를 넘기는 화면은 마지막 갱신 시각을 표시한다. 결제 완료 직후라면 쓰기 모델에서 식별자로 조회한다. 정산 보고서는 projection을 원본 주문 합계와 비교하여 단일 날짜만 재생성할 수 있어야 한다. 전체 이력 재처리는 별도 테이블에서 완료 후 전환하면 서비스 중단을 줄일 수 있다.

| 장애 | 확인 및 조치 |
| --- | --- |
| 중복 이벤트 | ID와 payload 대조, 합계 불변 |
| projection 실패 | 트랜잭션 롤백, 재시도 |
| 순서 역전 | 주문 버전 및 순서 조건 확인 |
| 오래된 이벤트 누락 | 쓰기 모델과 대조 후 재구축 |

이 설계는 읽기 모델이 명확히 달라 실제로 측정 가능한 이점이 있는 경우에만 도입한다.

## 참고 자료

- [Martin Fowler: CQRS](https://martinfowler.com/bliki/CQRS.html)
- [Microsoft Azure Architecture Center: CQRS pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs)
