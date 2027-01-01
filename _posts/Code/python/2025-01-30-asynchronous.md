---
title: "[Python] 파이썬 비동기(Asynchronous) 프로그래밍 완벽 가이드: 효율적인 동시성 처리의 핵심, 초보자도 쉽게 이해하는 방법"
excerpt: Asynchronous

categories:
  - python
tags:
  - [Python, Asynchronous, 비동기, 파이썬]

toc: true
toc_sticky: true
 
date: 2024-09-07
last_modified_at: 2027-01-02 04:10:00 +0900
---

# 파이썬 비동기(Asynchronous) 프로그래밍 완벽 가이드: 효율적인 동시성 처리의 핵심, 초보자도 쉽게 이해하는 방법

파이썬 비동기(Asynchronous) 프로그래밍은 여러 작업을 동시에 처리하고 효율성을 높이는 강력한 프로그래밍 패러다임입니다. 특히 I/O 바운드 작업(네트워크 요청, 파일 입출력 등)이 많은 환경에서 비동기 프로그래밍은 성능 향상에 큰 도움을 줍니다. 이 글에서는 파이썬 비동기 프로그래밍의 기본 개념, `asyncio` 모듈 사용법, 비동기 함수, 코루틴 등을 예제 코드와 함께 자세히 설명합니다.

## 1. 비동기 프로그래밍이란 무엇인가?

비동기 프로그래밍은 특정 작업이 완료될 때까지 기다리지 않고 다른 작업을 수행하는 방식입니다. 동기 프로그래밍과 달리, 비동기 프로그래밍은 여러 작업을 동시에 처리하여 전체 작업 시간을 단축할 수 있습니다.

## 2. asyncio 모듈

파이썬은 `asyncio` 모듈을 통해 비동기 프로그래밍을 지원합니다. `asyncio` 모듈은 이벤트 루프, 코루틴, Future 등 비동기 프로그래밍에 필요한 다양한 기능을 제공합니다.

### 2.1. 이벤트 루프(Event Loop)

이벤트 루프는 비동기 작업을 스케줄링하고 관리하는 역할을 합니다. 이벤트 루프는 비동기 작업의 완료를 감지하고, 완료된 작업을 처리합니다.

```python
import asyncio

async def main():
    print("Hello, Async!")

asyncio.run(main())
```

### 2.2. 코루틴(Coroutine)

async def 함수 호출은 coroutine 객체를 만들며, await하거나 Task로 스케줄링해야 실행됩니다. `async def` 키워드를 사용하여 코루틴을 정의합니다. `await` 키워드를 사용하여 코루틴 내부에서 다른 코루틴의 완료를 기다릴 수 있습니다.

```python
import asyncio

async def fetch_data():
    print("Fetching data...")
    await asyncio.sleep(1)  # 1초 동안 대기
    print("Data fetched!")
    return "Data"

async def main():
    data = await fetch_data()
    print(data)

asyncio.run(main())
```

### 2.3. Future

Future는 비동기 작업의 결과를 나타내는 객체입니다. Task는 coroutine의 실행과 완료 상태를 관리하는 Future의 하위 유형이며, `await` 키워드를 사용하여 Future 객체의 결과를 얻을 수 있습니다.

## 3. 비동기 함수

### 3.1. 비동기 함수 정의

`async def` 키워드를 사용하여 비동기 함수를 정의합니다.

```python
async def my_async_function():
    # 비동기 작업 수행
    await asyncio.sleep(1)
    return "Result"
```

### 3.2. 비동기 함수 호출

`await` 키워드를 사용하여 비동기 함수를 호출합니다.

```python
async def main():
    result = await my_async_function()
    print(result)

asyncio.run(main())
```

## 4. 비동기 프로그래밍 활용

### 4.1. 비동기 HTTP 요청

`aiohttp` 라이브러리를 사용하여 비동기 HTTP 요청을 수행할 수 있습니다.

```python
import asyncio
import aiohttp

async def fetch_url(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()

async def main():
    url = "https://www.example.com"
    data = await fetch_url(url)
    print(data[:100])  # 처음 100자 출력

asyncio.run(main())
```

### 4.2. 비동기 파일 입출력

`aiofiles` 라이브러리를 사용하여 비동기 파일 입출력을 수행할 수 있습니다.

```python
import asyncio
import aiofiles

async def read_file(filename):
    async with aiofiles.open(filename, mode='r') as f:
        contents = await f.read()
        return contents

async def main():
    contents = await read_file("my_file.txt")
    print(contents[:100])  # 처음 100자 출력

asyncio.run(main())
```

## 5. 결론

파이썬 비동기 프로그래밍은 I/O 바운드 작업이 많은 환경에서 효율성을 높이는 데 필수적인 기술입니다. `asyncio` 모듈과 다양한 비동기 라이브러리를 활용하여 더욱 빠르고 효율적인 파이썬 프로그램을 개발할 수 있습니다.
<br><br>

![비동기 함수 호출 자체가 항상 실행을 시작하는 것은 아니다.](/assets/images/editorial/python-asynchronous-deep-dive.svg)

*비동기 함수 호출 자체가 항상 실행을 시작하는 것은 아니다.*

## 6. await 순서와 실제 동시성 비교

await를 썼다고 모든 작업이 동시에 실행되는 것은 아니다. 첫 작업이 완료된 뒤 다음 coroutine을 await하면 순차적이다. 다음은 외부 API 없이 지연을 재현한다.

~~~python
import asyncio,time
async def fetch(i):
    await asyncio.sleep(.05)
    return i
async def main():
    start=time.perf_counter()
    sequential=[await fetch(i) for i in range(5)]
    t1=time.perf_counter()-start
    start=time.perf_counter()
    concurrent=await asyncio.gather(*(fetch(i) for i in range(5)))
    t2=time.perf_counter()-start
    assert sequential==concurrent==list(range(5))
    print(round(t1,3),round(t2,3))
asyncio.run(main())
~~~

이상적인 대기 비용은 순차 약 0.25초, 동시 약 0.05초다. 예제 실행에서는 순차 0.253초, 동시 0.051초가 측정됐다. 운영 API에서는 연결 풀과 서버 제한, 응답 크기가 실제 성능을 결정한다. aiohttp ClientSession은 호출마다 만들지 말고 수명이 긴 세션에서 재사용하고 timeout을 설정하며 raise_for_status()로 비정상 응답을 처리한다. aiofiles는 일반 파일 I/O를 스레드 풀로 넘기는 방식이며 OS에 따라 비동기 파일 처리의 구현은 다르다.

CPU 연산이나 time.sleep을 async 함수 안에서 그대로 실행하면 이벤트 루프가 멈춘다. blocking I/O는 asyncio.to_thread를 고려하고, 순수 Python CPU 집약 작업에는 process pool을 고려한다. Python 3.11+의 TaskGroup으로 실패 전파와 정리 범위를 명확히 하며 asyncio.timeout으로 전체 시간 예산을 설정할 수 있다.

- [Python asyncio 공식 문서](https://docs.python.org/3/library/asyncio-task.html)


[Top](#){: .btn .btn--primary }{: .align-right}
