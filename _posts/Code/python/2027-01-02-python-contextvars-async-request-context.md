---
title: "[Python] contextvars로 asyncio 요청 ID를 분리하는 방법"
excerpt: "ContextVar의 set/reset 및 create_task의 컨텍스트 복사, 비동기 요청 간 데이터 격리를 재현한다."
description: "ContextVar의 set/reset 및 create_task의 컨텍스트 복사, 비동기 요청 간 데이터 격리를 재현한다."
categories:
  - "python"
tags:
  - "Python"
  - "asyncio"
  - "contextvars"
  - "Concurrency"
  - "Observability"
toc: true
toc_sticky: true
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /python/python-contextvars-async-request-context/
---

동일한 이벤트 루프에서 여러 HTTP 요청이 교대로 실행될 때 전역 변수에 요청 ID를 쓰면 다른 요청의 로그나 감사 기록이 섞일 수 있다. 함수마다 ID 인자를 전달하기 곤란한 횡단 관심사에는 ContextVar를 고려한다.

![ContextVar의 set/reset 및 create_task의 컨텍스트 복사, 비동기 요청 간 데이터 격리를 재현한다.](/assets/images/coding/2027-01-02-python-contextvars-async-request-context-ko.svg)

## 1. Task별 논리적 컨텍스트

일반 전역 변수는 동일 프로세스에서 공유된다. threading.local은 쓰레드별 값을 관리하지만 많은 asyncio Task가 하나의 스레드에서 실행될 수 있어 부족하다. ContextVar의 값은 현재 논리적 컨텍스트에서 조회한다. asyncio.create_task는 생성할 때 현재 컨텍스트를 복사한다. 각 작업에서 변경한 바인딩이 다른 작업의 바인딩을 덮어쓰지 않는다.

set은 이전 바인딩을 복원할 수 있는 token을 반환한다. try-finally에서 reset(token)을 호출하면 예외나 취소가 발생해도 깨끗하게 스코프를 종료한다. 토큰은 해당 ContextVar와 컨텍스트에 맞게 한 번만 사용한다.

## 2. 실행 예제 (Python 3.8 이상)

두 요청이 asyncio.sleep(0)으로 실행 제어권을 양보해도 각각 올바른 값을 얻는지, 요청 밖의 컨텍스트가 초기값으로 돌아오는지 검증한다. 별도 패키지는 필요하지 않다.

```python
import asyncio
from contextvars import ContextVar

request_id = ContextVar("request_id", default="outside")

async def work():
    await asyncio.sleep(0)
    return request_id.get()

async def handle(name):
    token = request_id.set(name)
    try:
        child = asyncio.create_task(work())
        return await child
    finally:
        request_id.reset(token)

async def main():
    results = await asyncio.gather(handle("A"), handle("B"))
    assert results == ["A", "B"]
    assert request_id.get() == "outside"
    print(results, request_id.get())

asyncio.run(main())
```

**예상 출력**

```text
['A', 'B'] outside
```

## 3. 스냅샷과 공유 객체의 함정

Task에 복사되는 것은 컨텍스트의 바인딩이지 값의 깊은 복사가 아니다. ContextVar에 같은 dict나 list를 넣어 여러 Task가 수정하면 값 객체를 공유할 수 있다. 문자열이나 불변 레코드를 사용하거나 인스턴스 소유권을 별도로 관리한다. 새 Task가 생성된 뒤 부모가 값을 변경해도 이미 만들어진 Task의 바인딩에는 반영되지 않는다.

서버에서 요청 종료 후에도 살아 있는 background Task는 생성 시점 컨텍스트를 유지할 수 있다. 닫힌 요청 객체나 인증 토큰을 ContextVar에 넣고 무기한 보존하지 않는다. 스레드풀이나 별도 프로세스의 컨텍스트 전달은 실행 방식에 따라 다르다. Python의 asyncio.to_thread는 현재 컨텍스트를 전파하지만 임의 executor나 프로세스에서 자동 전파를 가정하지 않는다.

## 4. 운영 로그 적용과 테스트

로그 필터가 request_id.get()을 호출하도록 만들면 낮은 계층에서 ID 인자를 반복할 필요가 없다. 단, 인증 인가 판정의 유일한 전달 경로로 쓰기보다는 명시적인 사용자·권한 데이터를 사용한다.

- 동시에 100개 요청을 실행하고 각 결과가 입력 ID와 일치하는지 확인한다.
- 예외·취소 이후 컨텍스트 초기화를 시험한다.
- 중첩 set/reset이 바깥 컨텍스트를 복원하는지 확인한다.
- 백그라운드 작업은 독립 ID를 사용하거나 명시적 컨텍스트로 시작한다.

ContextVar는 동시성 상태 전달을 돕지만 공유된 가변 데이터 자체를 보호하지는 않는다.

## 참고 자료

- [Python / asyncio](https://docs.python.org/3/library/contextvars.html)
