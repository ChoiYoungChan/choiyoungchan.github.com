---
title: "[Data Structure] Segment Tree로 동적 구간 최솟값 조회와 점 갱신 구현"
excerpt: "세그먼트 트리의 결합 연산과 항등원, 반열린 구간 질의, O(log n) 갱신을 Python으로 구현합니다."
categories:
  - Data Structure
tags:
  - Data Structure
  - Segment Tree
  - Range Minimum Query
  - Python
  - Algorithm
toc: true
toc_sticky: true
date: 2027-01-01 00:12:06 +0900
last_modified_at: 2027-01-01 00:12:06 +0900
permalink: /data-structure/segment-tree-range-minimum/
---

## 계속 변경되는 배열의 구간 최솟값을 찾는다면?

센서의 최근 측정값 배열에서 특정 시간 범위의 최솟값을 조회하면서 일부 측정값을 갱신해야 한다고 하자. 매번 전체 범위를 탐색하면 O(n) 시간이 필요하다. 누적 합은 역연산을 이용할 수 있지만 최솟값은 누적 결과의 차이를 계산할 수 없다.

Segment Tree는 배열을 구간으로 나누고 각 구간의 집계값을 트리에 저장한다. 결합 법칙을 만족하는 연산과 항등원을 이용하여 여러 구간 집계를 지원할 수 있다.

## 1. 반복형 Segment Tree

min 연산의 항등원으로 양의 무한대를 사용한다. 배열 길이보다 크거나 같은 2의 제곱 leaf 개수를 준비하면 구현이 단순해진다.

```python
from math import inf

class MinTree:
    def __init__(self, a):
        if not a:
            raise ValueError("nonempty array required")
        self.n = len(a)
        self.size = 1
        while self.size < self.n:
            self.size *= 2
        self.tree = [inf] * (2 * self.size)
        self.tree[self.size:self.size + self.n] = a
        for i in range(self.size - 1, 0, -1):
            self.tree[i] = min(self.tree[2*i], self.tree[2*i+1])

    def update(self, i, value):
        if not 0 <= i < self.n:
            raise IndexError(i)
        p = i + self.size
        self.tree[p] = value
        p //= 2
        while p:
            self.tree[p] = min(self.tree[2*p], self.tree[2*p+1])
            p //= 2

    def query(self, left, right):
        # [left, right), empty range returns the identity
        if not 0 <= left <= right <= self.n:
            raise IndexError((left, right))
        left += self.size
        right += self.size
        answer = inf
        while left < right:
            if left & 1:
                answer = min(answer, self.tree[left])
                left += 1
            if right & 1:
                right -= 1
                answer = min(answer, self.tree[right])
            left //= 2
            right //= 2
        return answer

tree = MinTree([7, 2, 9, 4, 6])
assert tree.query(1, 4) == 2
tree.update(1, 10)
assert tree.query(1, 4) == 4
assert tree.query(2, 2) == inf
```

query는 [left,right)의 반열린 구간을 사용한다. 왼쪽 또는 오른쪽 경계가 완전한 부모 구간에 포함되지 않으면 해당 노드를 먼저 집계하고 나머지 범위를 부모 레벨로 올린다. 조회 범위를 겹치지 않는 저장 구간으로 나누는 방식이다.

## 2. 복잡도 분석

leaf 수는 n 이상이면서 2n 미만의 2의 제곱이다. 트리 구성은 O(n), 공간은 O(n). 갱신은 leaf에서 root까지 이동하므로 O(log n)이다. 구간 조회도 각 깊이에서 최대 두 경계 구간을 처리하므로 O(log n) 시간이다.

연산이 min 대신 합이면 같은 구조에 항등원 0을 사용한다. 행렬 곱처럼 교환 법칙이 성립하지 않는 결합 연산에서는 왼쪽부터 오른쪽의 순서를 보존하도록 두 개의 누적 결과를 구성해야 한다.

## 3. 검증 및 활용

무작위 배열을 만든 뒤 한 원소를 수정할 때마다 여러 구간의 min(a[l:r])와 query 결과를 비교한다. 첫·마지막 요소와 빈 구간, 길이가 2의 제곱이 아닌 사례도 포함한다.

점 갱신만 필요한 경우 이 구조로 충분하지만 구간 전체에 값을 더하거나 대입하려면 lazy propagation 등 추가 기법이 필요하다. 정적 최솟값 조회만 있는 경우에는 sparse table도 고려할 수 있다.

## 참고 자료

- [MIT OpenCourseWare 6.851: Advanced Data Structures](https://ocw.mit.edu/courses/6-851-advanced-data-structures-spring-2012/)
- [AtCoder Library: Segtree 공식 문서](https://atcoder.github.io/ac-library/production/document_en/segtree.html)
