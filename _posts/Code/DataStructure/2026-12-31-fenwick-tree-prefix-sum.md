---
title: "[Data Structure] Fenwick Tree: 로그 시간으로 누적 합 갱신과 조회하기"
excerpt: "Binary Indexed Tree의 lowbit 불변식, 인덱스 갱신 및 구간 합 쿼리를 Python으로 구현하고 복잡도를 분석합니다."
categories:
  - Data Structure
tags:
  - Data Structure
  - Fenwick Tree
  - Binary Indexed Tree
  - Prefix Sum
  - Python
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:10:00 +0900
permalink: /data-structure/fenwick-tree-prefix-sum/
---

## 누적 합 배열이 빠르지만 갱신에는 불리한 이유

배열의 구간 합을 자주 조회할 때 누적 합 배열을 만들면 O(1)에 계산할 수 있다. 그러나 원소 하나가 변경되면 그 뒤의 누적 합도 모두 변경되므로 최악 O(n)이 필요하다. 실시간 재고, 거래량, 이벤트 집계처럼 값이 계속 바뀌는 문제에는 Fenwick Tree가 적합하다.

Fenwick Tree(Binary Indexed Tree)는 O(n) 공간으로 점 갱신과 누적 합 조회를 각각 O(log n)에 지원한다.

## 1. lowbit와 저장 구간

1부터 시작하는 인덱스 i에 대해 `lowbit(i) = i & -i`는 이진수에서 가장 낮은 1의 값을 구한다. tree[i]에는 원래 배열의 (i-lowbit(i), i] 구간 합을 저장한다.

예를 들어 인덱스 12는 이진수 1100이고 lowbit는 4다. tree[12]는 원소 9~12의 합을 저장한다. prefix(13)은 tree[13]으로 13번째 원소를 읽고 tree[12]로 9~12를 읽은 다음 tree[8]을 더한다. 각 단계에서 서로 겹치지 않는 구간이 누적 합을 구성한다.

## 2. Python 구현

```python
class Fenwick:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (self.n + 1)
        for i, value in enumerate(values, 1):
            self.add(i, value)

    def add(self, i, delta):
        if not 1 <= i <= self.n:
            raise IndexError(i)
        while i <= self.n:
            self.tree[i] += delta
            i += i & -i

    def prefix(self, i):
        if not 0 <= i <= self.n:
            raise IndexError(i)
        result = 0
        while i:
            result += self.tree[i]
            i -= i & -i
        return result

    def range_sum(self, left, right):
        if not 1 <= left <= right <= self.n:
            raise IndexError((left, right))
        return self.prefix(right) - self.prefix(left - 1)

values = [5, 3, 7, 1, 4]
bit = Fenwick(values)
assert bit.range_sum(2, 4) == 11

bit.add(3, -2)
assert bit.range_sum(2, 4) == 9
assert bit.prefix(5) == 18
```

인덱스 0으로 add를 실행하면 lowbit(0)=0으로 반복문이 진행되지 않는 무한 루프가 발생할 수 있으므로 경계 검사가 중요하다. 대입 갱신 set(i, value)는 기존 값을 보관한 뒤 새 값과의 차이를 add에 전달하면 된다.

## 3. 복잡도와 한계

위 생성자는 add를 n번 호출하므로 O(n log n)이다. 이를 O(n)으로 개선하려면 tree[i]에 원소를 넣고 상위 구간 인덱스 i+lowbit(i)에 현재 합을 누적하는 방식으로 구축할 수 있다.

조회 시 이진수의 1비트를 제거하고, 갱신 시 상위 저장 구간으로 이동하므로 반복 횟수는 O(log n)이다. 배열 삽입이나 삭제는 인덱스 자체가 이동하기 때문에 이 구조가 직접 지원하는 연산은 아니다.

| 요구사항 | 적합한 구조 |
| --- | --- |
| 정적 구간 합 | 누적 합 |
| 점 갱신 + 구간 합 | Fenwick Tree |
| 구간 최솟값, 복합 집계 | Segment Tree |
| 순서 변경 또는 중간 삽입 빈번 | 별도 균형 트리 설계 |

구간 합은 prefix 오른쪽 값에서 왼쪽 값을 빼서 구할 수 있다. min 연산은 이 뺄셈과 같은 역연산이 없으므로 일반적인 Fenwick Tree 구현으로 동일하게 해결할 수 없다.

## 4. 무작위 테스트

```python
import random

rng = random.Random(42)
a = [0] * 32
bit = Fenwick(a)
for _ in range(1000):
    i = rng.randrange(len(a))
    delta = rng.randrange(-10, 11)
    a[i] += delta
    bit.add(i + 1, delta)
    left = rng.randrange(len(a))
    right = rng.randrange(left, len(a))
    assert bit.range_sum(left + 1, right + 1) == sum(a[left:right + 1])
```

나이브 구현과 무작위 비교하면 인덱스 경계와 음수 갱신 오류를 찾기 쉽다. 성능 측정은 테스트용 나이브 검증을 제외하고 서로 같은 연산 목록을 처리하는 시간을 비교한다.


![prefix(13)은 겹치지 않는 세 저장 구간을 더한다.](/assets/images/editorial/datastructure-fenwick-tree-prefix-sum-deep-dive.svg)

*prefix(13)은 겹치지 않는 세 저장 구간을 더한다.*

## 5. O(n) 초기 구축과 범위 검증

원소를 tree에 담은 뒤 작은 인덱스부터 상위 노드에 전파하면 매번 log n번 add를 호출할 필요가 없다.

~~~python
class FastFenwick(Fenwick):
    def __init__(self, values):
        self.n=len(values)
        self.tree=[0]+list(values)
        for i in range(1,self.n+1):
            parent=i+(i & -i)
            if parent<=self.n:
                self.tree[parent]+=self.tree[i]

import random
rng=random.Random(11)
for n in [0,1,3,17,100]:
    a=[rng.randrange(-100,101) for _ in range(n)]
    bit=FastFenwick(a)
    assert bit.tree==Fenwick(a).tree
    for i in range(n+1):
        assert bit.prefix(i)==sum(a[:i])
~~~

원본 배열의 길이가 n이라면 저장 슬롯은 n+1개이며 index 0은 사용하지 않는다. 1,000,000개 데이터의 prefix 연산은 20비트 이내의 set bit를 제거하므로 최대 약 20개 구간을 더한다. 정적 조회가 전부라면 누적 배열의 O(1) 질의가 더 빠르다. Fenwick Tree의 장점은 변화하는 데이터에서도 빠른 질의가 가능하다는 것이다.

분포의 누적 빈도를 저장할 때 이진 lifting으로 k번째 값을 찾을 수도 있지만 이때는 prefix가 단조 증가해야 하므로 빈도는 음수가 될 수 없다. 일반 음수 가중치 합에는 이 검색을 적용하면 안 된다.

## 참고 자료

- [Fenwick, A New Data Structure for Cumulative Frequency Tables (1994)](https://doi.org/10.1002/spe.4380240306)