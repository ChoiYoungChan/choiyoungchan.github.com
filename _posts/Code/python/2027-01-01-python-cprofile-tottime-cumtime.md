---
title: "[Python] cProfile로 성능 병목 찾기: tottime과 cumtime의 차이"
excerpt: "함수 호출 수와 누적 시간을 해석하고 실제 개선 전후를 timeit으로 검증하는 Python 프로파일링 방법입니다."
categories:
  - python
tags:
  - Python
  - cProfile
  - Performance
  - Profiling
  - timeit
toc: true
toc_sticky: true
date: 2027-01-01 00:06:15 +0900
last_modified_at: 2027-01-02
permalink: /python/python-cprofile-tottime-cumtime/
---

## 느린 코드의 원인을 추측하는 것보다 측정하기

프로그램에서 한 함수가 느려 보이더라도 실제로는 그 함수가 호출하는 하위 함수, 반복되는 I/O 또는 지나치게 많은 호출이 병목일 수 있다. cProfile은 Python 프로그램의 함수 호출 통계를 모으고 pstats는 결과를 정렬하여 확인할 수 있도록 한다.

## 1. 재현 가능한 성능 문제 만들기

아래 코드는 간단한 상품 목록에서 SKU를 반복 조회한다.

```python
# profile_demo.py
import cProfile
import pstats

def find(items, sku):
    for key, price in items:
        if key == sku:
            return price
    raise KeyError(sku)

def report(items, orders):
    return sum(find(items, sku) for sku in orders)

items = [(i, 1 + i % 10) for i in range(3000)]
orders = list(range(3000))

profiler = cProfile.Profile()
profiler.enable()
answer = report(items, orders)
profiler.disable()

pstats.Stats(profiler).sort_stats("cumulative").print_stats(10)
```

find는 호출당 최악 O(n)의 조회를 수행하고 주문 수 m만큼 반복한다. 전체 시간 복잡도는 O(nm)이다.

## 2. 결과의 열 해석

| 항목 | 의미 |
| --- | --- |
| ncalls | 함수 호출 횟수 (재귀가 있으면 primitive 호출 구분) |
| tottime | 하위 함수 시간을 제외한 함수 내부 시간 |
| cumtime | 해당 함수와 하위 호출에 소비한 누적 시간 |
| percall | 각각의 시간을 관련 호출 수로 나눈 값 |

최상위 report의 누적 시간이 크더라도 반드시 report 자체 내부 연산이 문제라는 뜻은 아니다. 호출 관계를 확인하고 find처럼 높은 호출 횟수와 내부 시간을 갖는 지점을 분석한다.

## 3. 개선 뒤 성능과 정답 검증

```python
def report_indexed(items, orders):
    index = dict(items)
    return sum(index[sku] for sku in orders)

assert report(items, orders) == report_indexed(items, orders)

import timeit
old = timeit.repeat(lambda: report(items, orders), number=1, repeat=5)
new = timeit.repeat(lambda: report_indexed(items, orders), number=1, repeat=5)
print("old minimum:", min(old))
print("new minimum:", min(new))
```

해시맵을 구성하고 반복 조회하면 평균 O(n+m) 시간으로 줄일 수 있다. 대신 O(n) 메모리가 필요하다. SKU가 중복될 수 있는 실제 데이터라면 find가 첫 값을 반환하고 dict는 마지막 값을 선택하는 차이가 생길 수 있으므로 고유 키 조건부터 검증해야 한다.

위 예제는 중복 없는 입력에서만 비교한다. Python 3.12.16 검증 환경에서 3,000개 × 3,000개 조회를 각각 5회 측정한 최솟값은 기존 약 0.130초, 인덱스 사용 약 0.00016초였다. 정답 일치도 확인했다. 실제 속도는 하드웨어, 데이터 크기 및 Python 구현에 따라 달라지므로 이 측정값은 한 환경의 사례다.

## 4. 프로파일링을 실제 업무에 적용할 때

cProfile을 실행하면 계측 오버헤드가 추가된다. 병목 후보를 찾는 데 활용하고 최종 속도 비교는 프로파일러를 끈 환경에서 수행한다. CPU 계산, 디스크, 외부 API 및 데이터베이스 대기시간은 원인이 다르므로 DB 요청 수나 네트워크 지연도 별도로 측정한다.

작은 입력, 평균적인 입력, 큰 입력을 구분하고 동일한 조건에서 재현한다. 성능 최적화는 정답이 바뀌지 않았다는 검증과 함께 수행해야 의미가 있다.

## 5. 호출 경로와 측정값 분리하기

![report에서 find로 전달되는 비용과 자체 시간의 차이](/assets/images/editorial/cprofile-call-cost.svg)

아래 예에서는 outer가 여러 번 inner를 호출합니다. profiler의 cumtime이 outer에 누적되지만 실제 연산은 inner에 집중되어 있습니다.

~~~python
import cProfile
import pstats
import io

def inner():
    return sum(i*i for i in range(1000))

def outer():
    return sum(inner() for _ in range(100))

p=cProfile.Profile()
assert p.runcall(outer)==100*sum(i*i for i in range(1000))
s=pstats.Stats(p,stream=io.StringIO())
entries=[(key,stats) for key,stats in s.stats.items()
         if key[2] in ("inner","outer")]
for key,stats in entries:
    cc,nc,tt,ct,callers=stats
    print(key[2],nc,round(tt,6),round(ct,6))
assert any(key[2]=="inner" and stats[1]==100 for key,stats in entries)
~~~

고정적으로 inner 호출 수가 100개라는 사실은 재현 가능하지만 시간 수치는 실행 환경에 따라 달라집니다. outer의 누적 시간과 inner의 누적 시간을 더하면 동일한 비용이 중복 집계될 수 있습니다. 누적 시간은 호출 계층을 따라 병목 위치를 좁히는 용도로 사용하세요.

### 반복 조회 개선의 추가 계약

동일 SKU를 여러 값에 매핑하는 원본이라면 dict(items)가 마지막 값으로 덮어쓴다는 점을 고려합니다. 고유 SKU를 검증하거나 첫 번째 값을 유지해야 할 경우 별도 구축 규칙을 명시합니다. 데이터 전송 시간이 더 큰 프로그램에서는 CPU profiling만으로 전체 지연 원인을 결정할 수 없으므로 I/O 계측을 병행합니다.

## 참고 자료

- [Python Profilers (cProfile, profile)](https://docs.python.org/3/library/profile.html)
- [Python timeit](https://docs.python.org/3/library/timeit.html)

[Top](#){: .btn .btn--primary }{: .align-right}
