---
title: "[Algorithm] 0/1 Knapsack의 1차원 DP: 역순 업데이트가 필요한 이유"
excerpt: "배낭 문제 점화식과 O(W) 메모리 최적화, 순방향 갱신 시 중복 선택 반례를 Python으로 검증합니다."
categories:
  - Algorithm
tags:
  - Algorithm
  - Dynamic Programming
  - Knapsack
  - Optimization
  - Python
toc: true
toc_sticky: true
date: 2027-01-01 01:16:02 +0900
last_modified_at: 2027-01-02
permalink: /algorithm/knapsack-one-dimensional-dp/
---

## 제한된 용량에서 최대 가치를 얻을 수 있을까?

각 물품의 무게 w_i와 가치 v_i가 정해져 있고 배낭의 최대 용량이 W라고 하자. 각 물품을 최대 한 번 선택하여 전체 무게가 W 이하인 가치 합의 최댓값을 찾는 것이 0/1 Knapsack 문제다.

무게가 작은 물품 또는 가치 대비 무게 비율이 높은 물품부터 선택하는 탐욕 알고리즘은 물품을 쪼갤 수 있는 fractional knapsack과 달리 일반 0/1 문제에서는 최적해를 보장하지 않는다.

## 1. 상태 정의

dp[i][c]를 처음 i개 물품만 사용해 용량 c 이하에서 얻을 수 있는 최대 가치라고 하자.

```text
dp[i][c] = dp[i-1][c]                        (c < w_i)
dp[i][c] = max(dp[i-1][c],
               dp[i-1][c-w_i] + v_i)         (c ≥ w_i)
```

현재 물품을 선택하지 않는 경우와 선택하는 경우 중 더 큰 가치를 선택한다. 빈 집합을 허용하므로 초기 값은 0이다.

## 2. 1차원 메모리로 최적화

```python
def knapsack(items, capacity):
    items = list(items)
    if capacity < 0 or any(w <= 0 for w, _ in items):
        raise ValueError("invalid capacity or item weight")
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for c in range(capacity, weight - 1, -1):
            dp[c] = max(dp[c], dp[c - weight] + value)
    return dp[capacity]

assert knapsack([(2, 3), (3, 4), (4, 5)], 5) == 7
assert knapsack([(2, 3)], 4) == 3
assert knapsack([], 5) == 0
```

현재 물품을 갱신할 때 c를 큰 값에서 작은 값으로 이동하면 dp[c-weight]는 아직 현재 물품으로 수정되지 않은 이전 행의 값이다. 따라서 같은 물품을 두 번 선택하지 않는다.

## 3. 순방향 반복의 반례

항목 하나 (무게 2, 가치 3), 용량 4인 예를 보자. c=2에서 dp[2]=3을 만들고 순방향으로 c=4를 갱신하면 dp[4]=dp[2]+3=6이 된다. 같은 물품을 두 번 사용한 것이다.

무제한 선택을 허용하는 unbounded knapsack에서는 양의 무게를 가진 같은 물품을 재사용할 수 있으므로 순방향 반복이 오히려 적합할 수 있다. 문제의 계약에 맞춰 반복 방향을 선택한다.

## 4. 복잡도와 한계

시간 O(nW), 최적화한 공간 O(W)이다. 입력 W가 큰 이진수로 주어지는 경우 이 시간은 입력 비트 길이에 대해 다항식이라고 단정할 수 없다. 따라서 pseudo-polynomial 알고리즘으로 분류한다.

전체 용량이 매우 크고 물품 가치가 작다면 가치 합을 상태로 바꾸는 DP를 검토할 수 있다. 실제 어떤 물품을 선택했는지 복원하려면 2차원 테이블이나 별도의 복원 정보를 관리한다.

## 5. 검증 전략

물품 수가 작은 경우 모든 부분집합을 열거하여 용량을 초과하지 않는 최대 가치를 구하고 DP 결과와 비교한다. 중량이 용량보다 큰 물품, 용량 0, 음수 가치가 있는 물품과 동률 최적해를 고려한다.

## 6. 이전 행과 현재 행의 관계를 그림으로 확인

![0/1 Knapsack DP의 용량 역순 갱신](/assets/images/editorial/knapsack-reverse-update.svg)

용량 5와 물품 (2,3), (3,4)를 차례로 처리하면 다음과 같은 DP 행이 됩니다.

| 물품 처리 | c=0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| 없음 | 0 | 0 | 0 | 0 | 0 | 0 |
| (2,3) | 0 | 0 | 3 | 3 | 3 | 3 |
| (3,4) | 0 | 0 | 3 | 4 | 4 | 7 |

두 번째 물품의 c=5는 이전 행에서 dp[2]+4=7을 읽고, 이후 c=3으로 이동합니다. 현재 행의 값을 참조하지 않으므로 같은 물품을 다시 선택하지 않습니다.

아래 코드는 위 knapsack 함수와 함께 실행하는 작은 입력의 교차 검증입니다.

~~~python
from itertools import combinations
from random import Random

def brute(items, capacity):
    best=0
    for k in range(len(items)+1):
        for selected in combinations(items,k):
            if sum(w for w,v in selected)<=capacity:
                best=max(best,sum(v for w,v in selected))
    return best

rng=Random(42)
for _ in range(300):
    items=[(rng.randrange(1,8),rng.randrange(-5,15))
           for _ in range(rng.randrange(0,9))]
    W=rng.randrange(0,16)
    assert knapsack(items,W)==brute(items,W)
~~~

각각의 DP 결과를 완전 탐색의 최대 가치와 비교합니다. 함수 시작 시 items를 list로 고정하여 generator 입력에서 사전 검증이 가변 입력을 소비하지 않도록 할 수 있습니다. 실수 단위의 무게 값은 그대로 배열 인덱스로 사용할 수 없으므로 정확한 정수 단위 변환 또는 다른 최적화 문제 모델을 고려해야 합니다.

## 참고 자료

- [MIT OpenCourseWare 6.006: Dynamic Programming](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [MIT OpenCourseWare 6.046J: Design and Analysis of Algorithms](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/)

[Top](#){: .btn .btn--primary }{: .align-right}
