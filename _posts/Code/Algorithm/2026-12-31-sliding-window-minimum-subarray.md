---
title: "[Algorithm] Sliding Window로 연속 부분 배열 최적화: O(n) 투 포인터의 조건"
excerpt: "음이 아닌 수의 최소 길이 합 문제를 슬라이딩 윈도우로 해결하고 음수 포함 시 왜 반례가 생기는지 분석합니다."
categories:
  - Algorithm
tags:
  - Algorithm
  - Sliding Window
  - Two Pointers
  - Prefix Sum
  - Python
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /algorithm/sliding-window-minimum-subarray/
---

## 모든 연속 구간을 검사하면 시간이 얼마나 걸릴까?

길이 n인 배열에서 연속 부분 배열의 합이 target 이상이 되는 최소 길이를 찾는다고 하자. 모든 시작점과 끝점을 검사하면 O(n²)개의 구간 후보가 있다. 모든 원소가 음이 아닌 수라는 조건이 있다면 sliding window로 O(n) 시간에 해결할 수 있다.

## 1. 범위를 늘리고 가능한 만큼 줄인다

오른쪽 포인터를 이동하면서 합을 증가시키고, 합이 target 이상일 동안 왼쪽 포인터를 이동해 길이를 줄인다. 목표를 만족하는 모든 축소 단계에서 최소 길이를 갱신한다.

```python
def min_subarray(target: int, nums: list[int]) -> int:
    if target <= 0 or any(x < 0 for x in nums):
        raise ValueError("positive target and nonnegative values required")

    left = 0
    total = 0
    best = len(nums) + 1

    for right, value in enumerate(nums):
        total += value
        while total >= target:
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1

    return 0 if best > len(nums) else best

assert min_subarray(7, [2, 3, 1, 2, 4, 3]) == 2
assert min_subarray(5, [0, 1, 1]) == 0
assert min_subarray(1, [0, 1, 0]) == 1
```

while이 중첩되어 있어도 왼쪽 포인터는 매번 앞으로 한 칸 움직이고 원소를 최대 한 번 제거한다. 오른쪽 포인터도 최대 n번 이동하므로 총 O(n)이고, 입력 배열을 제외한 보조 공간은 O(1)이다.

## 2. 왜 음수에서는 성립하지 않는가?

[1, -1, 5], target=5를 생각해 보자. 오른쪽 끝에 도달할 때 총합이 5이고 첫 원소를 제거하면 4가 된다. 알고리즘은 왼쪽 축소를 중단하지만 그다음 음수 -1을 제거하면 [5]라는 길이 1의 해를 얻을 수 있다. 즉, 왼쪽 제거 시 합이 항상 감소한다는 단조성 가정이 깨진다.

음을 포함하는 일반 문제에서는 prefix sum과 monotonic deque 등의 별도 알고리즘이 필요하다. 단순 sliding window 방식에 예외 분기만 붙여 모든 경우를 해결하려 해서는 안 된다.

## 3. 나이브 구현으로 무작위 테스트

```python
import random

def slow(target, a):
    best = len(a) + 1
    for i in range(len(a)):
        total = 0
        for j in range(i, len(a)):
            total += a[j]
            if total >= target:
                best = min(best, j - i + 1)
    return 0 if best > len(a) else best

rng = random.Random(42)
for _ in range(1000):
    a = [rng.randrange(6) for _ in range(rng.randrange(20))]
    target = rng.randrange(1, 30)
    assert min_subarray(target, a) == slow(target, a)
```

작은 무작위 데이터에 대해 단순한 정답 계산과 비교하면 경계 오류를 검출하기 쉽다. 성능은 별도로 여러 배열 크기에서 같은 입력을 대상으로 측정한다.

## 4. 실무 응용과 조건

연속 기간의 누적 이벤트량이 일정 기준을 처음 넘기는 최소 기간을 찾는 작업에 비슷한 구조를 적용할 수 있다. 거래 취소·환불처럼 음수가 있는 수량 또는 금액 데이터를 처리할 때는 단조성 조건이 실제로 만족되는지 반드시 점검한다. 알고리즘을 선택할 때 이름보다 입력 조건과 불변식이 더 중요하다.

## 5. 음수를 허용하는 경우의 Prefix Sum + Monotonic Deque

![누적합의 후보 인덱스를 단조 덱으로 관리하는 방식](/assets/images/editorial/sliding-minimum-prefix-deque.svg)

일반적인 음수 포함 문제에서 P[j]-P[i]≥target을 만족하는 최소 j-i를 구합니다. 이전 누적합의 값이 더 작고 인덱스가 더 최근이면 기존 큰 누적합 후보는 제거할 수 있습니다.

~~~python
from collections import deque

def shortest_signed(target,a):
    if target<=0:
        raise ValueError("positive target required")
    prefix=[0]
    for x in a:
        prefix.append(prefix[-1]+x)
    q=deque()
    best=len(a)+1
    for j,p in enumerate(prefix):
        while q and p-prefix[q[0]]>=target:
            best=min(best,j-q.popleft())
        while q and prefix[q[-1]]>=p:
            q.pop()
        q.append(j)
    return 0 if best>len(a) else best

assert shortest_signed(5,[1,-1,5])==1
assert shortest_signed(7,[2,-1,5,2])==2
assert shortest_signed(1,[-3,-2])==0
~~~

각 prefix 인덱스가 최대 한 번 들어오고 한 번 제거되므로 시간 O(n), 공간 O(n)입니다. 앞서 제시한 단순 brute-force slow 함수를 이용해 음수 포함 무작위 입력에서도 결과를 비교할 수 있습니다.

~~~python
import random
rng=random.Random(8)
for _ in range(500):
    a=[rng.randrange(-5,6) for _ in range(rng.randrange(20))]
    target=rng.randrange(1,20)
    assert shortest_signed(target,a)==slow(target,a)
~~~

음수가 없는 기존 투 포인터는 보조 공간 O(1)이므로 그 조건에서 더 간단합니다. 입력 계약을 확대하면 필요한 자료구조와 검증 조건도 달라집니다.

## 참고 자료

- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [Python 공식 문서: timeit](https://docs.python.org/3/library/timeit.html)

[Top](#){: .btn .btn--primary }{: .align-right}
