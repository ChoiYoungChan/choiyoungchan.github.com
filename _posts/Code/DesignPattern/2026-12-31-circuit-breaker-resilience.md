---
title: "[Design Pattern] Circuit Breaker: 장애가 다른 서비스로 전파되는 것을 줄이는 방법"
excerpt: "Closed, Open, Half-Open 상태 전이와 실패 임계값, 재시도 차이를 테스트 가능한 Python 예제로 설명합니다."
categories:
  - Design Pattern
tags:
  - Design Pattern
  - Circuit Breaker
  - Microservices
  - Resilience
  - Python
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /design-pattern/circuit-breaker-resilience/
---

## 실패한 서비스를 계속 호출하면 어떻게 되는가?

주문 서비스가 외부 결제 API를 호출하는데 응답마다 30초가 걸린다고 가정하자. 예외가 발생한 요청마다 즉시 다시 호출하면 API가 복구되기도 전에 요청이 쌓이고, 연결 풀이나 작업 스레드가 고갈될 수 있다. 단순 재시도만으로는 장애를 제어하기 어렵다.

Circuit Breaker는 반복되는 장애를 감지하면 외부 호출을 잠시 중단하고 빠르게 실패를 반환한다. 이후 제한적인 시험 호출 결과를 기준으로 복구 여부를 판단한다.

## 1. 세 가지 상태

| 상태 | 의미 | 상태 전이 |
| --- | --- | --- |
| Closed | 호출 허용 | 연속 실패 임계값 도달 시 Open |
| Open | 호출을 즉시 거부 | 대기시간 경과 시 Half-Open |
| Half-Open | 제한적인 시험 호출 허용 | 성공하면 Closed, 실패하면 Open |

서비스마다 적절한 실패 기준이 다르다. 인증 오류나 입력값 오류를 네트워크 장애와 같은 방식으로 누적하면 정상 서비스를 차단할 수 있다.

## 2. 상태 전이 학습용 구현

```python
class CircuitOpen(Exception):
    pass

class CircuitBreaker:
    def __init__(self, threshold, cooldown, clock):
        self.threshold = threshold
        self.cooldown = cooldown
        self.clock = clock
        self.failures = 0
        self.state = "closed"
        self.opened_at = None

    def call(self, operation):
        if self.state == "open":
            if self.clock() - self.opened_at < self.cooldown:
                raise CircuitOpen("temporarily unavailable")
            self.state = "half-open"

        try:
            result = operation()
        except (TimeoutError, ConnectionError):
            self.failures += 1
            if self.state == "half-open" or self.failures >= self.threshold:
                self.state = "open"
                self.opened_at = self.clock()
            raise

        self.failures = 0
        self.opened_at = None
        self.state = "closed"
        return result
```

이 예제는 순차 호출을 가정한다. 동시 요청을 허용하는 실제 서버에서는 상태 읽기와 전이를 원자적으로 관리하고 Half-Open이 허용하는 시험 호출 수를 제한해야 한다. 성숙한 라이브러리를 이용하는 편이 적합하다.

## 3. 실제 시간을 기다리지 않는 단위 테스트

```python
time = [0.0]
breaker = CircuitBreaker(2, 10.0, lambda: time[0])
calls = [0]

def failing():
    calls[0] += 1
    raise TimeoutError()

for _ in range(2):
    try:
        breaker.call(failing)
    except TimeoutError:
        pass

assert breaker.state == "open"
try:
    breaker.call(failing)
except CircuitOpen:
    pass

assert calls[0] == 2  # 외부 호출이 일어나지 않았다.
time[0] += 11.0
assert breaker.call(lambda: "OK") == "OK"
assert breaker.state == "closed"
```

가짜 시계를 주입하면 10초를 실제로 기다리지 않고 모든 상태 전이를 검증할 수 있다. 운영에서는 시스템 시각 변경의 영향을 적게 받는 단조 증가 시계를 사용한다.

## 4. Retry·Timeout·Bulkhead와 구분

- Timeout은 개별 요청의 기다리는 시간을 제한한다.
- Retry는 일시적 실패를 다시 시도한다.
- Circuit Breaker는 반복 실패를 감지해 후속 호출을 차단한다.
- Bulkhead는 자원 풀이나 동시 요청 수를 분리하여 한 장애가 전체 자원을 소모하지 않게 한다.

재시도 횟수와 총 대기시간에는 상한을 둔다. 호출자가 결과를 알기 전에 연결이 끊긴 쓰기 작업은 이미 상대방에서 실행됐을 가능성이 있다. 중복 청구나 중복 주문을 막으려면 멱등성 키 등 도메인 설계가 별도로 필요하다.

## 5. 운영에서 관찰할 지표

회로별 Open 횟수, 실제 외부 호출 건수, 거부 건수, 호출 지연 분포, Half-Open 성공률을 추적한다. 실패율이 높다는 이유만으로 임계값을 무작정 낮추지 않는다. 입력 검증 오류, 서비스 장애, 권한 오류를 구분한 뒤 복구 시간과 정상 처리율을 함께 평가해야 한다.


## Half-Open 시험 호출과 복구 실패 검증

![Half-Open 시험 호출과 복구 실패 검증](/assets/images/editorial/designpattern-circuit-breaker-resilience-deep-dive.svg)

회로가 열릴 때마다 cooldown 이후 단 하나의 시험 요청을 허용하면 복구 시 동시 요청이 한꺼번에 몰리는 문제를 줄일 수 있습니다. 아래는 네트워크 호출 없이 상태 변화만 실험하는 순차 모델입니다.

~~~python
class Breaker:
    def __init__(self,threshold=2,cooldown=10):
        assert threshold>0 and cooldown>=0
        self.threshold=threshold; self.cooldown=cooldown
        self.failures=0; self.opened=None; self.probe=False
    def admit(self,now):
        if self.opened is None: return True
        if now-self.opened<self.cooldown or self.probe: return False
        self.probe=True; return True
    def result(self,now,ok):
        if ok: self.failures=0; self.opened=None
        else:
            self.failures+=1
            if self.probe or self.failures>=self.threshold: self.opened=now
        self.probe=False
b=Breaker()
for t in (0,1):
    assert b.admit(t)
    b.result(t,False)
assert not b.admit(10)
assert b.admit(11) and not b.admit(11)
b.result(11,False)
assert not b.admit(20) and b.admit(21)
b.result(21,True)
assert b.admit(21)
print("cooldown, failed probe, recovered")
~~~

실패 2회로 t=1에서 열리고 t=11에서 시험 호출 실패 후 다시 t=21까지 열립니다. 실제 동시 서버에서는 admit과 result에 lock과 호출 generation을 도입하여 이전 세대의 느린 성공 응답이 새로운 장애 회로를 닫지 않도록 합니다. 실패로 집계하지 않는 비즈니스 예외가 Half-Open에서 발생하면 probe 플래그가 영구히 설정되지 않도록 finally에서 해제하고 상태 정책을 명시해야 합니다. upstream별 회로, 전체 timeout budget, exponential backoff+jitter를 함께 설계하세요. 초당 100건 중 timeout이 30초인 서비스는 정상상태 근사에서 최대 3,000건이 동시에 대기할 수 있습니다. 빠른 거부는 이 대기량을 줄이는 데 효과가 있지만 대체 응답이 오래된 데이터임을 표시해야 합니다.

## 참고 자료

- [Microsoft Azure Architecture Center: Circuit Breaker pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
- [Microsoft Azure Architecture Center: Retry pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)

[Top](#){: .btn .btn--primary }{: .align-right}
