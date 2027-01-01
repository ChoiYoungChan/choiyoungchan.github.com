---
title: "[Data Structure] Bloom Filter: 메모리 절약형 존재 여부 검사와 오탐 확률"
excerpt: "Bloom Filter의 비트 배열과 해시 함수, false positive 확률 추정, 최적 해시 개수 및 Python 실험을 설명합니다."
categories:
  - Data Structure
tags:
  - Data Structure
  - Bloom Filter
  - Hash
  - Probability
  - Python
toc: true
toc_sticky: true
date: 2027-01-01 00:44:13 +0900
last_modified_at: 2027-01-02 03:40:00 +0900
permalink: /data-structure/bloom-filter-false-positive/
---

## 이미 등록된 키를 확인하기 위해 모든 값을 저장해야 할까?

수백만 개의 키가 있는 저장소 앞단에서 존재 여부를 빠르게 판정하고 싶다면 Bloom Filter를 사용할 수 있다. 항목의 전체 값을 저장하지 않고 고정 크기 비트 배열에서 여러 해시 위치를 1로 설정한다.

일반적인 삽입 전용 Bloom Filter는 "없다"는 결과에 false negative가 발생하지 않는다. 하지만 "있을 수 있다"는 결과는 false positive일 수 있으므로 정확한 검증용 저장소가 필요하다.

## 1. 오탐 확률 근사

m개의 비트에 각 항목당 k개의 균일하고 독립적인 해시 위치를 설정하고 n개의 항목을 삽입한다고 가정한다.

```text
P(bit = 0) = (1 - 1/m)^(kn) ≈ exp(-kn/m)
P(false positive) ≈ (1 - exp(-kn/m))^k
k_opt ≈ (m/n) ln 2
```

원하는 false positive 확률 p를 목표로 하는 비트 수는 대략 m≈-n ln p/(ln 2)²다. 해시의 이상적인 균일성과 독립성을 가정한 근사여서 실제 구현과 워크로드에서는 실험으로 검증한다.

## 2. Python 예제

```python
import hashlib
import math

class Bloom:
    def __init__(self, capacity: int, error: float):
        if capacity <= 0 or not 0 < error < 1:
            raise ValueError("invalid configuration")
        self.m = math.ceil(-capacity * math.log(error) / math.log(2)**2)
        self.k = max(1, round(self.m / capacity * math.log(2)))
        self.bits = bytearray((self.m + 7) // 8)

    def positions(self, key: str):
        digest = hashlib.sha256(key.encode("utf-8")).digest()
        a = int.from_bytes(digest[:16], "big")
        b = int.from_bytes(digest[16:], "big") or 1
        for i in range(self.k):
            yield (a + i * b) % self.m

    def add(self, key):
        for pos in self.positions(key):
            self.bits[pos // 8] |= 1 << (pos % 8)

    def maybe_contains(self, key):
        return all(self.bits[p // 8] & (1 << (p % 8))
                   for p in self.positions(key))

bf = Bloom(1000, 0.01)
for i in range(1000):
    bf.add(f"stored-{i}")
assert all(bf.maybe_contains(f"stored-{i}") for i in range(1000))
false_positives = sum(
    bf.maybe_contains(f"other-{i}") for i in range(10000)
)
print("empirical FPR:", false_positives / 10000)
```

위 코드는 두 해시 값을 조합해 k개의 위치를 생성하는 교육용 double hashing 구현이다. 목표 오류율은 근사 설계값이며 측정 결과가 고정되어 있거나 정확히 1%라는 보장은 없다.

## 3. 삭제가 왜 어려운가?

하나의 비트는 여러 항목이 공유할 수 있다. 항목 하나를 삭제하기 위해 해당 비트를 0으로 변경하면 다른 항목에도 false negative가 발생할 수 있다. 삭제가 필요하면 Counting Bloom Filter나 정확한 저장 구조를 고려한다.

또한 설계 capacity를 크게 초과하여 항목을 계속 넣으면 비트가 대부분 1이 되어 false positive가 증가한다. 실제 등록 수와 점유율을 모니터링하고 필요하면 재구축 또는 확장 정책을 정한다.

## 4. 업무 활용과 검증

대규모 캐시에서 key가 확실히 없는 경우 비싼 저장소 조회를 생략하고, 있을 수 있는 경우 정확한 저장소를 확인하는 데 유용할 수 있다. 권한 부여나 결제 처리처럼 반드시 정확한 결정을 요구하는 작업을 Bloom Filter의 양성 결과만으로 실행해서는 안 된다.

삽입한 데이터에서는 false negative가 없는지 확인하고, 별도 미삽입 데이터로 false positive 비율을 측정한다. 메모리 크기와 해시 비용도 함께 비교한다.


![Bloom filter의 양성은 존재 가능성이지 확정이 아니다.](/assets/images/editorial/datastructure-bloom-filter-false-positive-deep-dive.svg)

*Bloom filter의 양성은 존재 가능성이지 확정이 아니다.*

## 5. 용량 초과 실험과 비용 평가

같은 필터에 설계 용량 대비 50%, 100%, 200%를 삽입하고 별도 10,000개의 미등록 키로 측정한다. 위 클래스 선언에 이어 실행한다.

~~~python
for count in [500, 1000, 2000]:
    f = Bloom(1000, .01)
    for i in range(count):
        f.add(f"stored-{i}")
    assert all(f.maybe_contains(f"stored-{i}") for i in range(count))
    actual = sum(f.maybe_contains(f"probe-{i}") for i in range(10000))/10000
    estimate = (1-math.exp(-f.k*count/f.m))**f.k
    occupancy = sum(v.bit_count() for v in f.bits)/f.m
    print(count, round(actual,4), round(estimate,4), round(occupancy,3))
~~~

이론적으로 1,000개에 1%를 목표로 하면 약 9,586bit, 즉 바이트 배열 약 1,199B와 해시 위치 7개가 필요하다. 실제 구성에서는 파이썬 객체, 해시 라이브러리 비용도 있다. 두 배 적재 시 이론 오탐율은 약 15.74%까지 상승한다. 고정 seed가 필요 없는 위 문자열 해시 예제에서는 500/1,000/2,000개 적재 후 10,000개 미등록 키의 오탐이 각각 0.03%, 0.98%, 15.39%로 측정됐다. 점유율이 예상보다 높으면 필터를 원본 키에서 재생성하는 시점과 새 필터 교체 시의 동시 쓰기를 설계해야 한다.

요청 중 실제 존재하지 않는 비율이 90%, 오탐이 1%라고 가정하면 원본 저장소 조회를 약 89.1% 생략할 수 있다(비존재 90% × 99%). 실제 속도 개선은 해시 계산 및 네트워크 왕복 시간을 포함해 측정한다. 필터가 원본 저장소와 동기화되지 않으면 최근 삽입을 잘못 거부할 수 있으므로 부정 결과로 쓰기/조회 자체를 생략할 때 업데이트 순서를 명확히 한다.

## 참고 자료

- [Bloom, Space/time trade-offs in hash coding with allowable errors (1970)](https://doi.org/10.1145/362686.362692)
- [Kirsch and Mitzenmacher, Less Hashing, Same Performance (2006)](https://doi.org/10.1007/11841036_42)