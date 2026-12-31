---
title: "[Algorithm] Parametric Search: 정답을 이분 탐색해 최소 처리 용량 구하기"
excerpt: "단조 predicate를 이용한 최소 용량 탐색, 이분 탐색 경계와 O(n log S) 복잡도를 물류 배치 예제로 설명합니다."
categories:
  - Algorithm
tags:
  - Algorithm
  - Binary Search
  - Parametric Search
  - Greedy
  - Python
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2026-12-31
permalink: /algorithm/parametric-search-minimum-capacity/
---

## 정렬되지 않은 데이터를 이분 탐색할 수 있을까?

일정 순서의 상품을 D일 안에 운송해야 하고 매일 한 번 적재한다고 가정하자. 상품 순서를 바꿀 수 없고 쪼갤 수도 없다. 가능한 최소 하루 운송 용량을 구하고 싶다.

이 문제에서 이분 탐색하는 대상은 상품 배열이 아니라 용량의 범위다. 용량 C로 가능한 일정이 있다면 더 큰 용량에서도 같은 일정을 사용할 수 있다. 가능 여부가 False에서 True로 단조롭게 변경되는 predicate를 찾는 것이 핵심이다.

## 1. 가능 여부를 O(n)에 계산

주어진 용량에서 가능한 한 많은 상품을 현재 날짜에 담고, 더 담을 수 없으면 다음 날로 이동한다. 양의 무게와 순서 유지 조건에서는 이 탐욕 방식이 필요한 날짜의 수를 최소화한다.

```python
def minimum_capacity(weights: list[int], days: int) -> int:
    if not weights or days < 1 or any(w <= 0 for w in weights):
        raise ValueError("positive weights and days required")

    def feasible(capacity: int) -> bool:
        if max_weight > capacity:
            return False
        used_days, load = 1, 0
        for weight in weights:
            if load + weight > capacity:
                used_days += 1
                load = 0
            load += weight
            if used_days > days:
                return False
        return True

    max_weight = max(weights)
    low, high = max_weight, sum(weights)
    while low < high:
        mid = low + (high - low) // 2
        if feasible(mid):
            high = mid
        else:
            low = mid + 1
    return low

assert minimum_capacity([1, 2, 3, 4, 5], 3) == 6
assert minimum_capacity([2, 8, 4], 1) == 14
assert minimum_capacity([2, 8, 4], 3) == 8
```

예를 들어 [1,2,3,4,5]는 용량 6으로 [1,2,3], [4], [5]로 나눌 수 있다. 용량 5로는 최소 4일이 필요하다.

## 2. 이분 탐색 불변식

탐색 구간 [low, high]에는 최소 가능한 용량이 반드시 존재한다. 최대 상품 무게보다 작은 용량은 불가능하고 총합 용량은 하루에 운송할 수 있다.

mid가 가능하면 정답은 mid 이하이므로 high=mid, 불가능하면 정답은 mid보다 크므로 low=mid+1이다. 매 반복마다 구간 크기가 줄어들어 low와 high가 같아질 때 종료한다.

각 가능 여부 검사는 O(n)이며 초기 범위 크기를 S라고 하면 총 시간 복잡도는 O(n log S), 보조 공간은 O(1)이다.

## 3. 탐욕 조건은 왜 필요한가?

상품 순서를 유지해야 한다면 현재 날짜에 넣을 수 있는 최대 접두 구간만큼 사용하는 편이 이후에 남는 물량을 줄인다. 어떤 가능 일정도 그 날짜에 용량을 넘겨 더 많은 접두 상품을 처리할 수 없으므로 이 선택을 반복해 필요한 최소 일수를 얻는다.

상품 순서를 바꿀 수 있거나 개별 날짜별 용량이 다르면 같은 predicate가 정답이라는 보장이 없다. 또한 비용 함수에 추가 할인이나 구간별 규칙이 있어 용량이 커져도 가능성이 낮아지는 경우에는 정답 이분 탐색 조건이 깨질 수 있다.

## 4. 검증 방법

작은 배열에 대해 가능한 모든 정수 용량을 최솟값부터 총합까지 검사하여 첫 feasible 결과와 이분 탐색 결과를 대조한다. 단일 상품, 모든 상품 무게 동일, 목표 일수가 상품 수보다 큰 경우를 포함한다. 데이터 범위가 큰 경우 정수 오버플로를 피하도록 합산과 mid 계산 방식도 확인한다.

## 참고 자료

- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [Python bisect: 이분 탐색의 경계 처리](https://docs.python.org/3/library/bisect.html)
