---
title: "[Python] 파이썬 컨텍스트 관리자(Context Managers) 완벽 가이드: 리소스 관리의 핵심, 초보자도 쉽게 이해하는 방법"
excerpt: context managers

categories:
  - python
tags:
  - [Python, context managers, 컨텍스트 관리자, 파이썬]

toc: true
toc_sticky: true
 
date: 2024-09-07
last_modified_at: 2027-01-02 02:45:00 +0900
---

# 파이썬 컨텍스트 관리자(Context Managers) 완벽 가이드: 리소스 관리의 핵심, 초보자도 쉽게 이해하는 방법

파이썬 컨텍스트 관리자(Context Managers)는 특정 코드 블록의 실행 전후에 필요한 작업을 자동으로 처리하는 기능을 제공합니다. 컨텍스트 관리자를 사용하면 파일, 네트워크 연결, 스레드 잠금 등 다양한 리소스를 효율적으로 관리하고 코드의 가독성을 높일 수 있습니다. 이 글에서는 파이썬 컨텍스트 관리자의 기본 개념, 사용법, 다양한 활용법을 예제 코드와 함께 자세히 설명합니다.

## 1. 컨텍스트 관리자(Context Managers)란 무엇인가?

컨텍스트 관리자는 `with` 문과 함께 사용되어 코드 블록의 실행 전후에 특정 작업을 자동으로 처리합니다. 예를 들어, 파일을 열고 닫거나, 네트워크 연결을 설정하고 해제하는 등의 작업을 자동으로 처리할 수 있습니다.

## 2. 컨텍스트 관리자 사용법

### 2.1. `with` 문

`with` 문은 컨텍스트 관리자를 사용하여 코드 블록을 실행합니다. `with` 문이 시작될 때 컨텍스트 관리자의 `__enter__` 메서드가 호출되고, 코드 블록이 종료될 때 `__exit__` 메서드가 호출됩니다.

```python
with open("my_file.txt", "w") as f:
    f.write("Hello, World!")
```

### 2.2. 컨텍스트 관리자 클래스

`__enter__`와 `__exit__` 메서드를 구현하여 사용자 정의 컨텍스트 관리자 클래스를 만들 수 있습니다.

```python
class MyContextManager:
    def __enter__(self):
        print("Entering context")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print("Exiting context")

with MyContextManager() as manager:
    print("Inside context")
```

### 2.3. `contextlib` 모듈

`contextlib` 모듈은 컨텍스트 관리자를 쉽게 만들 수 있도록 도와주는 도구를 제공합니다.

* `contextmanager` 데코레이터: 제너레이터 함수를 컨텍스트 관리자로 변환합니다.
* `closing` 함수: `close()` 메서드를 가진 객체를 컨텍스트 관리자로 변환합니다.

```python
from contextlib import contextmanager

@contextmanager
def my_context_manager():
    print("Entering context")
    try:
        yield
    finally:
        print("Exiting context")

with my_context_manager():
    print("Inside context")
```

## 3. 컨텍스트 관리자 활용

### 3.1. 파일 처리

파일을 열고 닫는 작업을 자동으로 처리합니다.

```python
with open("my_file.txt", "r") as f:
    contents = f.read()
    print(contents)
```

### 3.2. 네트워크 연결

네트워크 연결을 설정하고 해제하는 작업을 자동으로 처리합니다.

```python
import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect(("www.example.com", 80))
    # 네트워크 통신 코드
```

### 3.3. 스레드 잠금

스레드 잠금을 설정하고 해제하는 작업을 자동으로 처리합니다.

```python
import threading

lock = threading.Lock()
with lock:
    # 스레드 안전 코드
```

### 3.4. 데이터베이스 연결

데이터베이스 객체에 따라 자동 처리의 범위가 다릅니다. sqlite3 연결의 with 문은 트랜잭션을 관리할 뿐 연결 자체를 닫지 않습니다.

```python
import sqlite3

with sqlite3.connect("my_database.db") as conn:
    cursor = conn.cursor()
    # 데이터베이스 작업 코드
```

## 4. 결론

파이썬 컨텍스트 관리자는 리소스를 효율적으로 관리하고 코드의 가독성을 높이는 데 유용한 도구입니다. `with` 문과 `contextlib` 모듈을 활용하여 더욱 안전하고 효율적인 파이썬 코드를 작성할 수 있습니다.

![컨텍스트 관리자 — 리소스 확보 — with 블록 / 예외 — finally 정리](/assets/images/editorial/context-managers-deep-dive.svg)

*컨텍스트 관리자 개념도 (설명용).* 

## 5. 예외가 발생해도 정리되는 컨텍스트 관리자

yield 이후 코드만 작성하면 블록 내부 예외가 yield 위치로 전달되어 정리 코드가 건너뛰어질 수 있다. finally를 사용한다.

~~~python
from contextlib import contextmanager
events = []

@contextmanager
def resource():
    events.append("acquire")
    try:
        yield "handle"
    finally:
        events.append("release")

try:
    with resource() as handle:
        assert handle == "handle"
        raise ValueError("failed")
except ValueError:
    pass

assert events == ["acquire", "release"]
~~~

클래스 기반 관리자의 __exit__가 True를 반환하면 예외를 억제한다. 별도로 의도하지 않았다면 False 또는 None을 반환하여 오류를 전파하는 편이 좋다. __enter__에서 실패하면 __exit__는 호출되지 않으므로 일부 리소스만 확보한 경우에도 직접 정리해야 한다.

## 6. SQLite의 트랜잭션과 연결 수명은 다르다

SQLite 연결을 with에 직접 전달하면 트랜잭션을 commit/rollback하지만 연결을 닫지는 않는다. 다음처럼 closing과 중첩하면 둘을 모두 관리할 수 있다.

~~~python
import sqlite3
from contextlib import closing
with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY)")
    with db:
        db.execute("INSERT INTO orders VALUES (1)")
    try:
        with db:
            db.execute("INSERT INTO orders VALUES (2)")
            raise RuntimeError("rollback")
    except RuntimeError:
        pass
    assert db.execute("SELECT id FROM orders").fetchall() == [(1,)]
try:
    db.execute("SELECT 1")
except sqlite3.ProgrammingError:
    print("closed")
else:
    raise AssertionError("connection open")
~~~

파일 여러 개처럼 실행 중 확보하는 리소스 개수가 바뀌면 contextlib.ExitStack에 등록하고 역순 정리를 활용할 수 있다. 비동기 연결에서는 async with와 asynccontextmanager를 고려한다. [Python with 문](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement) · [sqlite3 연결 컨텍스트](https://docs.python.org/3/library/sqlite3.html#how-to-use-the-connection-context-manager)

<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
