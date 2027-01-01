---
title: "일시적 API 장애에 대응하는 Retry 패턴: Exponential Backoff와 Full Jitter"
excerpt: "재시도 폭주를 방지하는 대기 수식, 제한시간, 멱등성, Python 가상 시간 검증과 운영 지표를 설명합니다."
categories:
  - "Design Pattern"
tags:
  - "Design Pattern"
  - "Retry"
  - "Backoff"
  - "Jitter"
  - "Python"
  - "Reliability"
toc: true
toc_sticky: true
date: 2027-01-01 13:33:25 +0900
last_modified_at: 2027-01-02
permalink: /design-pattern/retry-exponential-backoff-full-jitter/
---

## 일시적인 실패를 극복하려다 장애를 더 확대하면?

외부 API가 503을 반환하거나 연결 시간이 초과될 때 한 번 더 요청하면 성공하는 경우가 있다. 하지만 모든 클라이언트가 같은 간격으로 반복 요청하면 복구 중인 서버에 부하가 집중된다. 예를 들어 1,000개 클라이언트가 동시에 실패한 뒤 1초마다 재시도하면 초당 1,000개의 추가 요청이 몰릴 수 있다.

재시도는 신뢰성을 높이는 도구이지만, 무한 반복은 복구를 방해한다. 실패 원인을 분류하고 전체 소요 시간과 시도 횟수를 제한해야 한다.

## 1. 지수 백오프와 Full Jitter

i를 실패 후 첫 재시도부터 0으로 세고 기본 대기 b, 최대 대기 C를 정의한다.

```text
upper(i) = min(C, b × 2^i)
delay(i) ~ Uniform(0, upper(i))
E[delay(i)] = upper(i) / 2
```

b=0.2초, C=1초일 때 초반 대기 구간은 [0, 0.2], [0, 0.4], [0, 0.8], 이후 [0, 1.0]이다. 모든 연결에 고정 지연을 주면 동시 실패한 요청의 다음 실행이 다시 겹치지만, 무작위 대기를 주면 재시도 시점을 분산할 수 있다. 이 방식이 모든 상황의 성공이나 서버 과부하 방지를 보장하지는 않는다.

## 2. 횟수와 전체 시간 제한을 동시에 둔다

HTTP 호출의 연결·응답 제한시간과 전체 작업 deadline은 다른 개념이다. 시도 4회에 각각 3초씩 허용하면 최악의 경우 대기 시간을 제외하고도 12초가 걸린다. 전체 작업의 예산이 3초라면 다음 시도는 남은 시간만 전달받아야 한다.

아래 구현은 실제 HTTP 라이브러리에 독립적인 예제다. operation에 남은 시간 예산을 넘기므로 실제 네트워크 구현에서는 그 값을 I/O timeout으로 적용해야 한다.

```python
import random
import time

class TransientError(Exception):
    pass

def retry(operation, *, attempts=4, budget=3.0, base=0.2,
          cap=1.0, clock=time.monotonic, sleep=time.sleep,
          rng=random.random):
    if attempts < 1 or budget <= 0 or base <= 0 or cap <= 0:
        raise ValueError("invalid retry policy")

    deadline = clock() + budget
    for i in range(attempts):
        remaining = deadline - clock()
        if remaining <= 0:
            raise TimeoutError("retry budget exhausted")
        try:
            return operation(remaining)
        except TransientError:
            if i == attempts - 1:
                raise
            delay = rng() * min(cap, base * 2**i)
            if delay >= deadline - clock():
                raise TimeoutError("no time for another attempt")
            sleep(delay)

# deterministic test with a virtual clock
now = [0.0]
calls = []
def clock():
    return now[0]
def sleep(seconds):
    now[0] += seconds
def operation(timeout):
    calls.append(timeout)
    if len(calls) < 3:
        raise TransientError("temporary outage")
    return "OK"

assert retry(operation, clock=clock, sleep=sleep,
             rng=lambda: 0.5) == "OK"
assert len(calls) == 3
assert abs(now[0] - 0.3) < 1e-9
print("OK, attempts:", len(calls), "wait:", round(now[0], 2))
```

출력은 `OK, attempts: 3 wait: 0.3`이다. 가상 시계를 쓰므로 실제 대기 없이 테스트할 수 있다. TransientError만 재시도하며 입력 오류 등 다른 예외는 그대로 전달한다. 이 코드만으로 operation 내부의 블로킹을 강제로 중단할 수는 없다.

## 3. 무엇을 다시 보낼 수 있는가?

| 사례 | 기본 대응 |
|---|---|
| 일시적인 연결 실패 | 남은 예산 내에서 재시도 검토 |
| 서버의 순간적 503 | 백오프 및 서버 지시 적용 |
| 429 | Retry-After가 있으면 해석하고 한도 준수 |
| 400 잘못된 요청 | 입력 수정 전 반복 금지 |
| 권한 오류 | 권한 상태 확인, 같은 요청 무한 반복 금지 |
| 결제 또는 주문 타임아웃 | 거래 상태 확인, 멱등 키 없이는 중복 실행 주의 |

서버가 주문을 처리했지만 응답만 잃어버렸을 수 있다. 결제나 작업 생성 호출에는 서버가 제공하는 멱등 키 또는 요청 상태 조회를 사용한다. 같은 업무 요청을 새 ID로 재생성하는 것은 재시도와 다르다. 예제는 Retry-After를 구현하지 않으므로 실제 HTTP 어댑터에서 적용한다.

## 4. 서비스 계층에서 재시도가 곱해지는 문제

A→B→C 각 계층이 최초 포함 3회 호출하면 최악의 경우 C 호출 수가 3³=27까지 늘 수 있다. 재시도하는 계층을 한 곳으로 모으거나 전체 요청의 시도 예산을 공유한다. 이미 다른 곳에서 retry하는 SDK와 앱 코드의 이중 설정도 확인한다.

회로 차단기나 동시 실행 제한은 재시도와 다른 목적을 가진다. 백오프는 추가 요청의 타이밍을 조절하고, 동시 실행 제한은 동시에 처리되는 수를 제한한다. 서비스가 지속적으로 실패할 때는 신규 요청 수 자체를 낮춰야 할 수 있다.

## 5. 운영 성능과 실패 사례 검증

단위 테스트에서는 첫 성공, 첫 실패 후 성공, 마지막까지 실패, 예산 소진, 재시도 금지 오류를 별도로 확인한다. 통합 시험에서는 503과 제한시간 초과가 반복될 때 실제 호출 수가 제한 범위 안에 있는지, 동시 요청이 특정 시점에 몰리지 않는지를 기록한다.

관측 지표는 최종 성공률, 최초 실패율, 전체 시도 수/요청 수, 최종 지연 p95·p99, 예산 초과 수다. 성공률만 높아지고 호출 비용과 지연이 급증했다면 개선이라고 보기 어렵다.



## 6. 동시 재시도 분산을 수치로 검증하기

첫 재시도 대기 상한이 1초인 1,000개 요청을 100ms 단위로 집계해 고정 대기와 Full Jitter를 비교해 보자. 실제 서버를 호출하지 않는 시뮬레이션이다.

![Jitter 분산을 가상 실험으로 비교](/assets/images/editorial/designpattern-retry-exponential-backoff-full-jitter-deep-dive.svg)

*1000 동시 요청 → 고정: 1개 구간 → Full jitter: 10개 구간*

~~~python
import random
from collections import Counter
rng=random.Random(42)
fixed=Counter([9]*1000)
jitter=Counter(min(9,int(rng.random()*10)) for _ in range(1000))
assert sum(jitter.values())==1000
print("fixed peak",max(fixed.values()))
print("jitter peak",max(jitter.values()),sorted(jitter.items()))
~~~

고정 대기 peak=1000, 무작위 대기 peak=117로 실험에서 관측됐다. 고정 대기는 한 구간에 1,000개가 몰리고 jitter는 평균 100개씩 분산하지만 개별 구간의 수는 달라진다. 실제 트래픽에서는 실패 시각과 연결 비용도 영향을 준다. 재시도 총량을 낮추는 것이 아닌 실행 시간을 분산하는 것임을 구분한다. 위 retry 함수의 operation이 제한시간을 무시하면 전체 deadline을 넘길 수 있으므로 I/O 계층의 취소·timeout을 적용한다. Retry-After가 남은 시간보다 길면 지금 작업에서는 종료하고 이후 일정에 처리한다.

## 참고 자료

- [AWS Builders' Library: Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
- [AWS Architecture Blog: Exponential Backoff And Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)