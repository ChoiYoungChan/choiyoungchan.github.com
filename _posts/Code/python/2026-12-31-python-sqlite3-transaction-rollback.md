---
title: "[Python] sqlite3 트랜잭션과 롤백: 여러 데이터 변경을 함께 성공시키는 방법"
excerpt: "SQLite 데이터베이스의 트랜잭션을 Python sqlite3로 제어하여 일부 SQL만 성공하는 문제를 예방하고 실패 시 변경을 롤백하는 방법입니다."
categories:
  - python
tags:
  - Python
  - SQLite
  - SQL
  - Transaction
  - Rollback
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /python/python-sqlite3-transaction-rollback/
---

## 재고만 줄고 주문이 등록되지 않는다면?

간단한 주문 관리 프로그램에서 재고 수량을 먼저 변경하고 주문 테이블에 기록한다고 가정해 봅시다. 재고 변경은 성공했지만 주문 등록 과정에서 데이터베이스 오류가 발생하면 두 테이블의 상태가 서로 맞지 않습니다. 관련된 SQL 변경을 하나의 작업 단위로 관리해야 합니다.

**트랜잭션(Transaction)은 여러 데이터베이스 작업을 한 단위로 묶어 성공하면 반영하고 실패하면 취소할 수 있게 하는 기능입니다.** `COMMIT`은 변경 내용을 확정하고, `ROLLBACK`은 확정되지 않은 트랜잭션 변경을 되돌립니다. SQLite와 Python의 표준 sqlite3 모듈만으로 이를 실습할 수 있습니다.

## 1. 샘플 데이터베이스 구성하기

아래 예제는 외부 패키지가 필요 없으며 Python 3.12 이상을 사용합니다. `:memory:` 옵션으로 프로그램 실행 중에만 유지되는 임시 데이터베이스를 만들고, `autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL`과 `isolation_level=None`을 사용해 예제에서 SQL `BEGIN`, `COMMIT`, `ROLLBACK`을 직접 제어합니다.

```python
import sqlite3

conn = sqlite3.connect(
    ":memory:",
    autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL,
    isolation_level=None,
)
conn.execute("CREATE TABLE inventory (id INTEGER PRIMARY KEY, qty INTEGER CHECK(qty >= 0))")
conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, qty INTEGER CHECK(qty > 0))")
conn.execute("INSERT INTO inventory VALUES (1, 10)")
```

초기 재고 수량은 10개입니다. 주문 ID에는 기본키가 지정되어 있으므로 동일한 ID로 주문을 다시 생성하려 하면 제약 조건 오류가 발생합니다.

## 2. 트랜잭션 함수 작성하기

위 코드를 작성한 파일 바로 아래에 다음 함수를 추가합니다.

```python
def place_order(order_id, quantity):
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("Invalid quantity")

    conn.execute("BEGIN IMMEDIATE")
    try:
        cur = conn.execute(
            "UPDATE inventory SET qty = qty - ? WHERE id = 1 AND qty >= ?",
            (quantity, quantity),
        )
        if cur.rowcount != 1:
            raise ValueError("Insufficient stock")

        conn.execute(
            "INSERT INTO orders (id, qty) VALUES (?, ?)",
            (order_id, quantity),
        )
        conn.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
```

재고가 충분한 경우에만 `UPDATE`가 반영되도록 SQL 조건을 작성합니다. 조건에 맞는 행이 없으면 예외를 발생시킵니다. 주문을 기록하는 SQL까지 모두 성공한 경우에만 트랜잭션을 확정합니다. 데이터 값에는 문자열 연결 대신 `?`를 사용한 매개변수 바인딩을 적용합니다.

## 3. 성공과 실패 결과 확인하기

```python
def show_state():
    qty = conn.execute("SELECT qty FROM inventory WHERE id = 1").fetchone()[0]
    count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    print(f"재고: {qty}, 주문: {count}")

try:
    place_order(100, 3)
    show_state()
    try:
        place_order(100, 2)  # 이미 있는 주문 ID
    except sqlite3.IntegrityError:
        print("중복 주문 실패, 롤백 실행")
    show_state()
finally:
    conn.close()
```

파일을 `transaction_demo.py`로 저장하고 `python transaction_demo.py`를 실행하면 예상 출력은 다음과 같습니다.

```text
재고: 7, 주문: 1
중복 주문 실패, 롤백 실행
재고: 7, 주문: 1
```

두 번째 주문에서는 재고 2개를 줄이는 SQL이 먼저 실행된 후 중복 주문 ID 오류가 발생합니다. 트랜잭션을 롤백했으므로 재고는 다시 7개이며 주문 건수도 변하지 않습니다.

## 실무에서 주의할 점

SQLite는 동시에 활성화할 수 있는 쓰기 트랜잭션에 제한이 있으므로 트랜잭션을 오래 유지하면 다른 쓰기 작업이 대기하거나 실패할 수 있습니다. 데이터 변경은 짧게 처리하고 외부 HTTP 호출처럼 오래 걸리는 작업을 트랜잭션 내부에서 불필요하게 실행하지 않습니다. `BEGIN IMMEDIATE`는 쓰기 트랜잭션을 시작할 때 잠금을 획득하려고 시도합니다. 실제 파일 DB의 잠금 충돌에는 적절한 시간 제한 및 오류 처리도 필요합니다.

Python 버전에 따라 sqlite3의 트랜잭션 제어 옵션과 기본값이 다를 수 있습니다. 이 예제에서는 명시적 SQL 제어를 사용하므로 자동 트랜잭션 모드와 혼합하지 않습니다. 또한 데이터베이스 롤백은 외부 API에서 이미 완료한 결제나 파일 전송을 자동 취소하지 않습니다. 외부 시스템의 처리 결과는 별도의 재시도 및 중복 방지 전략이 필요합니다.



## 4. 전체 취소 대신 부분 작업을 복구하는 SAVEPOINT

한 번의 배치에 필수 주문과 선택적인 메모가 섞여 있는 경우, 메모 기록 실패 때문에 주문 전체를 취소할 필요가 없는 업무 규칙도 있다. SQL SAVEPOINT는 현재 트랜잭션 안에 복구 위치를 둔다. 다음 실습에서는 성공 주문 하나를 남기되 중복 부가 기록만 취소한다.

![트랜잭션 안의 SAVEPOINT](/assets/images/editorial/python-python-sqlite3-transaction-rollback-deep-dive.svg)

*BEGIN → SAVEPOINT / rollback → COMMIT*

~~~python
import sqlite3
db=sqlite3.connect(":memory:", isolation_level=None)
db.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY)")
db.execute("CREATE TABLE notes(id INTEGER PRIMARY KEY)")
db.execute("BEGIN")
try:
    db.execute("INSERT INTO orders VALUES (1)")
    db.execute("SAVEPOINT optional_note")
    try:
        db.execute("INSERT INTO notes VALUES (1)")
        db.execute("INSERT INTO notes VALUES (1)")
    except sqlite3.IntegrityError:
        db.execute("ROLLBACK TO optional_note")
    finally:
        db.execute("RELEASE optional_note")
    db.execute("COMMIT")
except Exception:
    if db.in_transaction: db.execute("ROLLBACK")
    raise
assert db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]==1
assert db.execute("SELECT COUNT(*) FROM notes").fetchone()[0]==0
print("orders=1 notes=0")
db.close()
~~~

ROLLBACK TO는 저장점 이후 변경만 취소하며 트랜잭션을 끝내지 않는다. RELEASE 뒤 바깥 COMMIT까지 성공해야 영속화된다. 필수적인 재고 감소와 주문 등록이라면 기존 예제처럼 전체 롤백이 맞다. BEGIN IMMEDIATE가 잠금을 얻지 못하면 예외가 날 수 있으므로 짧은 재시도는 작업 전체를 단위로 하고, 이미 성공한 주문을 다시 처리하지 않도록 외부 요청 ID에 유일 제약을 둔다.

### 참고 자료

- [Python 공식 문서: sqlite3](https://docs.python.org/3/library/sqlite3.html)
- [SQLite 공식 문서: Transaction](https://www.sqlite.org/lang_transaction.html)