---
title: "[Data Structure] Sparse Table: 멱등 연산으로 정적 구간 최솟값 O(1) 질의"
excerpt: "2의 거듭제곱 구간 전처리와 중복 블록이 허용되는 멱등 연산의 O(1) 질의를 구현하고 Segment Tree와 비교한다."
description: "2의 거듭제곱 구간 전처리와 중복 블록이 허용되는 멱등 연산의 O(1) 질의를 구현하고 Segment Tree와 비교한다."
categories:
  - "Data Structure"
tags:
  - "Data Structure"
  - "Sparse Table"
  - "Range Minimum Query"
  - "Idempotence"
  - "Python"
toc: true
toc_sticky: true
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /data-structure/sparse-table-idempotent-range-query/
---

변경되지 않는 센서 로그에서 하루에도 수천 번 특정 구간의 최소값을 찾는다고 하자. 매번 구간을 순회하면 큰 구간에서 비용이 증가한다. 입력이 정적이고 최소값·최대값·GCD처럼 중복 계산이 결과를 바꾸지 않는 연산이라면 Sparse Table이 적합하다.

![2의 거듭제곱 구간 전처리와 중복 블록이 허용되는 멱등 연산의 O(1) 질의를 구현하고 Segment Tree와 비교한다.](/assets/images/coding/2027-01-02-sparse-table-idempotent-range-query-ko.svg)

## 1. 전처리 점화식

T[k][i]는 인덱스 i에서 시작하는 길이 2^k 구간의 최솟값이다. T[0][i]=A[i]이고, k≥1이면 T[k][i]=min(T[k-1][i], T[k-1][i+2^(k-1)]) 이다. 이전 레벨의 인접한 두 구간을 합쳐 현재 행을 계산한다. 가능한 시작 위치만 저장하면 행의 길이는 n-2^k+1이다.

질의 [l,r]의 길이 m=r-l+1, k=floor(log₂ m), p=2^k를 정한다. 두 구간 [l,l+p-1]과 [r-p+1,r]은 전체 범위를 덮으며 서로 겹칠 수 있다. min(x,x)=x라는 멱등성이 있으므로 min(T[k][l], T[k][r-p+1])이 정확한 답이다. 합계는 x+x≠x이므로 같은 방식으로 계산하면 중복 구간이 두 번 세어진다.

## 2. Python 구현과 전수 테스트

닫힌 구간 [left,right]를 사용하고 정수 bit_length로 로그를 계산해 부동소수점 반올림을 피한다. 길이 6 배열의 가능한 21개 구간을 모두 일반 min 결과와 비교한다.

```python
class SparseMin:
    def __init__(self, values):
        if not values:
            raise ValueError("empty input")
        self.n = len(values)
        self.table = [list(values)]
        k = 1
        while 1 << k <= self.n:
            half = 1 << (k - 1)
            prev = self.table[-1]
            self.table.append([
                min(prev[i], prev[i + half])
                for i in range(self.n - (1 << k) + 1)
            ])
            k += 1

    def query(self, left, right):
        # Inclusive endpoints
        if not 0 <= left <= right < self.n:
            raise IndexError("invalid range")
        k = (right - left + 1).bit_length() - 1
        size = 1 << k
        row = self.table[k]
        return min(row[left], row[right - size + 1])

a = [7, 3, 8, -2, 4, 6]
rmq = SparseMin(a)
for l in range(len(a)):
    for r in range(l, len(a)):
        assert rmq.query(l, r) == min(a[l:r + 1])
print(rmq.query(1, 4), rmq.query(0, 0))
```

**예상 출력**

```text
-2 7
```

## 3. 자료구조 비교

| 방법 | 구축 시간 | 질의 | 점 수정 |
|---|---|---|---|
| 선형 스캔 | O(1) | O(m) | O(1) |
| Sparse Table | O(n log n) | O(1) | 일반적으로 재구축 |
| Segment Tree | O(n) | O(log n) | O(log n) |

Sparse Table은 O(n log n) 공간을 사용하고 전처리 비용을 많은 질의에 나눠서 상쇄한다. Segment Tree는 입력이 자주 변하거나 합계 같은 결합적이지만 멱등적이지 않은 연산을 다루기 좋다. Python 리스트의 객체 참조 비용을 포함한 실제 메모리를 데이터 규모에 맞게 측정한다.

## 4. 테스트와 실제 적용

- 길이 1, 2의 거듭제곱 구간, 전체 범위, 중복값, 음수, 잘못된 인덱스를 확인한다.
- 임의 배열을 생성하여 1,000개 질의를 선형 구현과 비교한다.
- 데이터가 자주 갱신된다면 Sparse Table을 갱신할 때 발생하는 비용을 평가한다.
- 로그의 정적 스냅샷에서 최솟값 또는 최댓값 질의를 반복하고, 새 로그는 다른 스냅샷을 구축한다.

멱등성은 이 두 블록 방식의 핵심이다. 구간 합계처럼 멱등적이지 않은 연산은 Prefix Sum이나 Segment Tree를 선택하는 것이 낫다.

## 참고 자료

- [Data Structure / Sparse Table](https://cp-algorithms.com/data_structures/sparse-table.html)
