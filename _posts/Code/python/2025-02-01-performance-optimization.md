---
title: "[Python] 파이썬 성능 최적화 완벽 가이드: 코드 속도 향상의 모든 것, 초보자도 쉽게 이해하는 방법"
excerpt: performance optimization

categories:
  - python
tags:
  - [Python, performance optimization, 서브스트링, 파이썬]

toc: true
toc_sticky: true
 
date: 2024-09-07
last_modified_at: 2027-01-02 02:45:00 +0900
---

# 파이썬 성능 최적화 완벽 가이드: 코드 속도 향상의 모든 것, 초보자도 쉽게 이해하는 방법

파이썬 성능 최적화는 코드 실행 속도를 향상시키고 자원 사용량을 줄이는 과정입니다. 파이썬은 다양한 최적화 기법과 도구를 제공하여 개발자가 효율적인 코드를 작성할 수 있도록 지원합니다. 이 글에서는 파이썬 성능 최적화의 기본 개념, 다양한 최적화 기법, 프로파일링 도구 등을 예제 코드와 함께 자세히 설명합니다.

## 1. 성능 최적화란 무엇인가?

성능 최적화는 코드의 실행 속도를 향상시키고 자원(CPU, 메모리 등) 사용량을 줄이는 과정입니다. 성능 최적화는 다음과 같은 이점을 제공합니다.

* 프로그램 실행 속도 향상
* 자원 효율성 증대
* 사용자 경험 향상
* 서버 비용 절감

## 2. 성능 최적화 기법

### 2.1. 알고리즘 및 자료구조 선택

효율적인 알고리즘과 자료구조를 선택하는 것은 성능 최적화의 기본입니다. 시간 복잡도와 공간 복잡도를 고려하여 적절한 알고리즘과 자료구조를 선택해야 합니다.

* **예시:** 리스트 대신 집합(set) 또는 딕셔너리(dict)를 사용하여 검색 속도 향상

### 2.2. 루프 최적화

루프는 코드 실행 시간을 많이 소모하는 부분입니다. 루프를 최적화하여 성능을 향상시킬 수 있습니다.

* **예시:** 불필요한 연산 제거, 루프 횟수 감소, 리스트 컴프리헨션 사용

```python
# 느린 코드
result = []
for i in range(1000000):
    result.append(i * 2)

# 빠른 코드
result = [i * 2 for i in range(1000000)]
```

### 2.3. 함수 호출 최적화

함수 호출은 오버헤드를 발생시킬 수 있습니다. 불필요한 함수 호출을 줄이고, 함수 내부에서 반복되는 연산을 줄여야 합니다.

* **예시:** 불필요한 반복 호출 제거, 반복적으로 계산하는 불변 값을 미리 계산. 람다도 일반 함수와 마찬가지로 호출 비용이 있습니다.

### 2.4. 내장 함수 및 라이브러리 활용

CPython의 많은 내장 함수와 NumPy의 일부 연산은 네이티브 코드로 구현됩니다. 다만 변환 비용이나 Python 콜백이 지배적이면 오히려 느려질 수 있어 측정이 필요합니다.

* **예시:** `map()`, `filter()`, `reduce()` 함수, NumPy, Pandas 라이브러리 사용

### 2.5. 메모리 최적화

불필요한 객체 생성을 줄이고, 제너레이터(generator)를 사용하여 메모리 사용량을 줄일 수 있습니다.

* **예시:** 제너레이터 표현식 사용, 큰 파일 처리 시 메모리 매핑 사용

```python
# 결과를 모두 보관하는 리스트
result = [i * 2 for i in range(1000000)]

# 지연 평가하여 메모리를 절약하는 표현
result = (i * 2 for i in range(1000000))  # 제너레이터 표현식
```

### 2.6. 프로파일링 도구 활용

프로파일링 도구를 사용하여 코드의 성능 병목 지점을 파악하고 최적화할 수 있습니다.

* **cProfile:** 코드 실행 시간 분석
* **line_profiler:** 함수 라인별 실행 시간 분석
* **memory_profiler:** 메모리 사용량 분석

## 3. 프로파일링 도구 사용법

### 3.1. cProfile

```python
import cProfile

def my_function():
    # 성능 분석할 코드
    pass

cProfile.run('my_function()')
```

### 3.2. line_profiler

별도 패키지 설치 후 kernprof -l -v script.py 등 해당 도구의 실행 방식으로 사용한다. 일반 Python 실행에서 @profile이 자동 정의되는 것은 아니다.

```python
@profile
def my_function():
    # 성능 분석할 코드
    pass

my_function()
```

### 3.3. memory_profiler

별도 라이브러리를 설치해야 하며 실제 실행 환경에서 import 또는 도구 실행 방식으로 profile을 제공한다. 표준 라이브러리로는 아래 tracemalloc 예제를 사용할 수 있다.

```python
@profile
def my_function():
    # 메모리 분석할 코드
    pass

my_function()
```

## 4. 결론

파이썬 성능 최적화는 코드 실행 속도를 향상시키고 자원 사용량을 줄이는 데 필수적인 과정입니다. 다양한 최적화 기법과 프로파일링 도구를 활용하여 더욱 효율적인 파이썬 코드를 작성할 수 있습니다.

![성능 측정 — 기준값·동등성 — 리스트 O(nm) — 집합 평균 O(n+m)](/assets/images/editorial/performance-optimization-deep-dive.svg)

*성능 측정 개념도 (설명용).* 

## 5. 측정부터 시작하는 실제 최적화

100만 건의 주문 중 블랙리스트 고객을 제외하는 예를 생각하자. 블랙리스트가 길어질수록 리스트의 in 연산은 최악 O(m), 집합은 해시 충돌이 일반적이지 않다는 가정에서 평균 O(1)이다. 전체 복잡도는 각각 O(nm), O(n+m)이며 집합 구축 비용 O(m)도 포함한다.

~~~python
from timeit import repeat

blocked = list(range(500))
blocked_set = set(blocked)
orders = list(range(20_000))

def use_list():
    return sum(i not in blocked for i in orders)

def use_set():
    return sum(i not in blocked_set for i in orders)

assert use_list() == use_set() == 19_500
for function in (use_list, use_set):
    print(function.__name__, min(repeat(function, number=3, repeat=5))/3)
~~~

두 함수가 같은 값 19,500을 반환하는지 먼저 확인한다. 그다음 각각 3회 실행을 5번 반복한 최솟값을 비교한다. 한 실행 환경에서 리스트 약 0.103초, 집합 약 0.00083초로 측정되었다(집합 구축 제외). 이를 보편적인 성능 향상 배수로 해석하지 않는다. 작은 입력이면 집합을 구축하는 비용이 더 클 수 있으며 실제 시간은 CPU와 파이썬 버전에 따라 다르다. 반복 조회가 아니라 한 번만 검사한다면 집합 구성 시간까지 측정해야 한다.

## 6. 메모리와 CPU를 구분한다

제너레이터는 리스트와 달리 한 번에 모든 결과를 보관하지 않는다. 그러나 반복 소비가 필요하면 다시 계산해야 하므로 언제나 빠른 것은 아니다. 다음 코드는 peak 메모리를 비교한다.

~~~python
import tracemalloc
def peak(task):
    tracemalloc.start()
    try:
        total = task()
        _, memory = tracemalloc.get_traced_memory()
        return total, memory
    finally:
        tracemalloc.stop()

a = peak(lambda: sum([x*x for x in range(100_000)]))
b = peak(lambda: sum(x*x for x in range(100_000)))
assert a[0] == b[0] == 333328333350000
assert b[1] < a[1]
print(a[1], b[1])
~~~

실제 서비스에서는 cProfile의 cumulative time으로 상위 병목을 찾고, DB 쿼리 횟수·네트워크 대기와 CPU 연산을 분리한다. 최적화 전후 p50·p95 응답시간과 메모리 최고치를 같은 데이터로 측정하자. 함수 인라인 또는 람다 변환만으로 빨라진다고 가정하지 않는다.

[Python timeit](https://docs.python.org/3/library/timeit.html) · [tracemalloc](https://docs.python.org/3/library/tracemalloc.html)

<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
