---
title: "[Python] asyncio.TaskGroup과 Semaphore: 병렬 작업 수명과 동시 실행 수 제한"
excerpt: "Python 3.11 구조적 동시성, 실패 전파, Semaphore 제한 및 요청 타임아웃을 재현 가능한 예제로 설명합니다."
categories:
  - python
tags:
  - Python
  - asyncio
  - TaskGroup
  - Semaphore
  - Concurrency
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:10:00 +0900
permalink: /python/python-taskgroup-semaphore/
---

## 비동기 작업을 모두 시작하면 처리량이 항상 증가하는가?

100개의 API 요청을 동시에 실행하면 한 번에 작업을 시작할 수는 있다. 하지만 네트워크 연결 수, 서버 부하, 외부 API 할당량을 초과할 수 있다. 일부 작업이 실패했을 때 나머지 작업이 백그라운드에 남는 문제도 고려해야 한다.

Python 3.11의 TaskGroup은 여러 비동기 작업의 수명을 하나의 블록 안에서 관리하도록 돕고 Semaphore는 특정 구간을 동시에 실행할 수 있는 작업 수를 제한한다.

## 1. 최대 네 개의 작업만 동시에 처리하기

```python
import asyncio

async def fetch_one(i: int) -> str:
    await asyncio.sleep(0.05)
    return f"result-{i}"

async def run(ids: list[int], limit: int = 4) -> dict[int, str]:
    if limit <= 0:
        raise ValueError("limit must be positive")

    lock = asyncio.Semaphore(limit)
    results: dict[int, str] = {}

    async def worker(i: int):
        async with lock:
            async with asyncio.timeout(1.0):
                results[i] = await fetch_one(i)

    async with asyncio.TaskGroup() as group:
        for i in ids:
            group.create_task(worker(i))

    return results

if __name__ == "__main__":
    print(asyncio.run(run(list(range(20)))))
```

이 예제에서는 TaskGroup 블록의 정상 종료 시 그룹 안의 모든 작업이 완료되어 있다. Semaphore는 한 번에 최대 네 개의 fetch_one 실행을 허용한다. timeout은 세마포어 대기를 시작하기 전이 아니라 획득한 후에 적용하므로 실제 처리 시간만 제한한다.

## 2. 실패 전파와 취소

TaskGroup 내부의 작업에서 CancelledError가 아닌 예외가 발생하면 그룹의 다른 작업이 취소되고, 그룹을 종료한 뒤 필요한 예외가 ExceptionGroup 형태로 전파된다. 예를 들어 아래처럼 의도적으로 실패한 작업을 확인할 수 있다.

```python
async def fail():
    raise ValueError("invalid response")

async def test_failure():
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(fail())
            group.create_task(asyncio.sleep(100))
    except* ValueError as errors:
        print(len(errors.exceptions))
        
asyncio.run(test_failure())
```

작업을 독립적으로 성공·실패 처리하는 배치라면 각 worker 내부에서 예상 가능한 요청 실패를 분리해 기록하는 설계가 적합하다. 모든 예외를 무조건 삼키거나 CancelledError를 억제하면 구조적 동시성이 의도한 종료 제어를 깨뜨릴 수 있다.

## 3. 동시 실행 수와 초당 요청 수는 별개다

Semaphore(4)는 동시에 네 개의 호출만 허용하지만, 요청이 10ms에 끝나면 초당 수백 회를 시작할 수 있다. 초당 10회로 제한된 API라면 별도의 토큰 버킷이나 시간 간격 제한이 필요하다.

또한 위 구현은 입력마다 Task 하나를 만들기 때문에 수백만 작업에는 메모리 부담이 있다. 대량 입력을 스트리밍 처리하려면 asyncio.Queue(maxsize=...)와 고정 수의 worker를 결합하여 대기 작업의 개수까지 제한한다.

## 4. 실험과 관찰

- limit = 1, 4, 16으로 변경해 처리 시간과 동시 요청 수를 비교한다.
- fetch_one 내부에서 시작/종료 시 활성 카운터를 갱신해 최댓값이 limit을 넘지 않는지 검증한다.
- 일부 요청에 1초 이상의 지연을 넣어 TimeoutError와 취소 동작을 확인한다.
- 재시도 정책을 추가할 경우 전체 요청 시간 예산과 멱등성을 별도로 검토한다.

병렬 요청의 성공 기준에는 응답 속도뿐 아니라 할당량, 오류율, 대기시간과 종료 시 남은 작업이 없는지도 포함되어야 한다.


![작업 수와 대기 열 자체를 제한하여 백프레셔를 만든다.](/assets/images/editorial/python-python-taskgroup-semaphore-deep-dive.svg)

*작업 수와 대기 열 자체를 제한하여 백프레셔를 만든다.*

## 5. 수십만 작업에서 대기 태스크의 메모리 제한

Semaphore는 실행 구간을 제한할 뿐 생성된 Task 수를 제한하지 않는다. 고정된 worker 수와 queue를 함께 사용하면 입력이 생산되는 속도가 소비 속도를 초과할 때 producer가 기다린다.

~~~python
import asyncio
async def process():
    q=asyncio.Queue(maxsize=8)
    out={}
    active=peak=0
    async def worker():
        nonlocal active,peak
        while True:
            i=await q.get()
            if i is None: return
            active+=1
            peak=max(peak,active)
            try:
                await asyncio.sleep(.002)
                out[i]=i*i
            finally:
                active-=1
    async with asyncio.TaskGroup() as tg:
        for _ in range(4):
            tg.create_task(worker())
        for i in range(50):
            await q.put(i)
        for _ in range(4):
            await q.put(None)
    assert out=={i:i*i for i in range(50)}
    assert peak<=4
    print("peak",peak)
asyncio.run(process())
~~~

이 예제는 결과 전체를 dict에 저장하므로 입력이 정말 크다면 결과도 스트리밍 저장으로 전환해야 한다. sentinel은 실제 데이터 None과 충돌하지 않는 별도 객체로 만드는 것이 일반적이다. 작업 중 예외가 발생하면 TaskGroup이 producer와 다른 worker의 범위를 정리한다.

시간 제한의 시작 위치도 계약이다. queue 대기 시간을 포함한 응답 deadline이 필요한 경우 각 요청의 절대 마감 시각을 기록하고 실제 시작 시 남은 시간을 계산한다. 429 오류에 대해 서버가 Retry-After를 제공하면 그 시간을 존중하고, 재시도 최대 횟수와 전체 deadline을 동시에 제한한다.

## 참고 자료

- [Python asyncio TaskGroup과 작업 취소](https://docs.python.org/3/library/asyncio-task.html#task-groups)
- [Python asyncio Semaphore](https://docs.python.org/3/library/asyncio-sync.html#semaphore)
- [Python asyncio Queue](https://docs.python.org/3/library/asyncio-queue.html)