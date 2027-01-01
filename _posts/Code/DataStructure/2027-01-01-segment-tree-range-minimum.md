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
last_modified_at: 2027-01-02 03:40:00 +0900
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


![배열의 한 값이 변할 때 해당 leaf에서 root까지만 갱신한다.](/assets/images/editorial/datastructure-segment-tree-range-minimum-deep-dive.svg)

*배열의 한 값이 변할 때 해당 leaf에서 root까지만 갱신한다.*

## 4. 무작위 비교 테스트와 실제 쿼리 선택

트리 구현의 버그는 2의 제곱이 아닌 크기에서 자주 발생한다. 다음은 표준 라이브러리만 사용해 작은 배열에서 질의 결과를 직접 비교하는 검증이다. 위 MinTree 선언에 이어 실행한다.

~~~python
import random
rng = random.Random(31)
for n in [1, 3, 5, 8, 17, 63]:
    a = [rng.randint(-9, 9) for _ in range(n)]
    tree = MinTree(a)
    for _ in range(200):
        i = rng.randrange(n)
        a[i] = rng.randint(-100,100)
        tree.update(i,a[i])
        l,r = sorted(rng.choices(range(n+1), k=2))
        assert tree.query(l,r) == min(a[l:r], default=inf)
print("1200 comparisons passed")
~~~

n=1,000,000에서 트리 깊이는 약 20이다. 넓은 구간 질의는 최대 약 40개 노드 집계로 처리할 수 있지만, 직접 최솟값 탐색은 최악 1,000,000개 값을 확인한다. 점 갱신 자체는 배열에서 O(1), 트리에서는 O(log n)이다. 하지만 질의가 희소하고 변경이 거의 없다면 배열 자체가 더 단순하고 작다. sparse table은 정적 배열에서 O(n log n) 전처리 후 min O(1), Fenwick tree는 prefix 합에 효율적이지만 일반적인 임의 구간 min 및 값 증가·감소를 모두 처리하기 어렵다.

입력에 NaN이 들어가면 min의 비교 순서에 따라 예상과 다른 결과를 얻을 수 있다. 센서 결측치는 None 등의 별도 표현으로 필터링하거나 결측치 자체를 별도 집계하는 정책을 선택한다. 동시에 여러 작성자가 트리를 수정할 때는 원자적인 전체 질의 스냅샷이나 잠금이 필요하다.

## 참고 자료

- [MIT OpenCourseWare 6.851: Advanced Data Structures](https://ocw.mit.edu/courses/6-851-advanced-data-structures-spring-2012/)
- [AtCoder Library: Segtree 공식 문서](https://atcoder.github.io/ac-library/production/document_en/segtree.html)