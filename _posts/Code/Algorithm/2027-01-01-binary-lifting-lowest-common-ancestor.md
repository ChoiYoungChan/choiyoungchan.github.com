---
title: "Binary Lifting으로 최소 공통 조상(LCA) 질의 최적화하기"
excerpt: "트리의 조상 테이블 구축, 깊이 맞추기, 불변식, Python 구현과 시간·메모리 트레이드오프를 설명합니다."
categories:
  - "Algorithm"
tags:
  - "Algorithm"
  - "Tree"
  - "Binary Lifting"
  - "LCA"
  - "Python"
toc: true
toc_sticky: true
date: 2027-01-01 13:08:24 +0900
last_modified_at: 2027-01-02
permalink: /algorithm/binary-lifting-lowest-common-ancestor/
---

## 조직도에서 두 노드의 공통 상사를 반복적으로 찾는다면?

루트가 정해진 트리에서 두 노드의 LCA(Lowest Common Ancestor)는 두 노드 모두의 조상인 노드 중 가장 깊은 노드다. 디렉터리 트리의 공통 경로, 계층별 단위 관계, 트리 경로 길이 계산 등에 활용할 수 있다.

부모를 한 칸씩 따라 올라가는 방법은 단순하지만 일자형 트리에서는 질의 하나에 최악 O(n)이 걸린다. 구조가 고정되어 있고 수많은 질의가 들어온다면 전처리 비용을 지불하고 질의를 O(log n)으로 줄이는 방법이 유리하다.

## 1. 2의 거듭제곱만큼 이동할 수 있는 조상 테이블

up[j][v]를 v에서 2^j칸 위의 조상으로 정의한다. 루트의 부모는 루트 자신으로 둔다. 재귀식은 다음과 같다.

```text
up[0][v] = parent[v]
up[j][v] = up[j-1][ up[j-1][v] ]
```

예를 들어 깊이 13인 노드를 깊이 0까지 올리려면 13=8+4+1을 이용한다. 1씩 13번 움직이는 대신 테이블을 세 번 조회한다. 최대 깊이가 n-1이므로 n.bit_length()개의 행이면 모든 깊이 차이를 표현할 수 있다.

## 2. LCA 질의의 두 단계와 불변식

먼저 깊이가 더 큰 노드의 깊이를 다른 노드와 같게 맞춘다. 이때 두 노드가 같으면 그 노드가 LCA다. 다르면 가장 큰 점프부터 확인하며 조상이 서로 다른 경우에만 두 노드를 동시에 올린다.

동일 깊이의 두 노드에서 같은 거리 위의 조상이 서로 다르다면 두 노드는 여전히 공통 조상보다 아래에 있다. 반대로 조상이 같다면 해당 점프로 너무 멀리 갈 수 있으므로 건너뛴다. 마지막에 서로 다른 두 노드는 같은 부모를 가지게 되고, 그 부모가 가장 깊은 공통 조상이다.

## 3. Python 구현과 경계 사례

```python
from collections import deque

class LCA:
    def __init__(self, n, edges, root=0):
        if n <= 0 or not 0 <= root < n or len(edges) != n - 1:
            raise ValueError("expected a nonempty tree")
        adj = [[] for _ in range(n)]
        for u, v in edges:
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError("invalid vertex")
            adj[u].append(v)
            adj[v].append(u)

        self.depth = [-1] * n
        parent = [root] * n
        self.depth[root] = 0
        q = deque([root])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if self.depth[v] == -1:
                    parent[v] = u
                    self.depth[v] = self.depth[u] + 1
                    q.append(v)
        if -1 in self.depth:
            raise ValueError("tree must be connected")

        self.up = [parent]
        for _ in range(1, n.bit_length()):
            prev = self.up[-1]
            self.up.append([prev[prev[v]] for v in range(n)])

    def query(self, a, b):
        n = len(self.depth)
        if not (0 <= a < n and 0 <= b < n):
            raise ValueError("invalid vertex")
        if self.depth[a] < self.depth[b]:
            a, b = b, a
        diff = self.depth[a] - self.depth[b]
        for j, row in enumerate(self.up):
            if diff & (1 << j):
                a = row[a]
        if a == b:
            return a
        for row in reversed(self.up):
            if row[a] != row[b]:
                a, b = row[a], row[b]
        return self.up[0][a]

tree = LCA(7, [(0,1),(0,2),(1,3),(1,4),(2,5),(5,6)])
assert tree.query(3, 4) == 1
assert tree.query(3, 6) == 0
assert tree.query(5, 6) == 5
assert tree.query(2, 2) == 2
print("all tests passed")
```

코드는 BFS로 부모와 깊이를 만든다. n-1개 간선 및 연결성 확인으로 입력이 무향 트리라는 조건을 확인한다. 재귀 DFS를 쓰지 않아 긴 일자형 트리에서도 Python의 재귀 깊이 제한에 걸리지 않는다. 동일 노드, 부모·자식, 루트만 공유하는 노드, 형제 노드를 모두 테스트한다.

## 4. 비용 비교와 적용 기준

| 방법 | 전처리 | 질의 최악 | 메모리 |
|---|---:|---:|---:|
| 부모 포인터 따라가기 | O(n) | O(n) | O(n) |
| Binary Lifting | O(n log n) | O(log n) | O(n log n) |

n=100,000이면 17개 행이 필요하다. 32비트 정수 배열로 저장하면 테이블만 약 6.8MB지만 Python 리스트는 객체 및 참조에 더 많은 비용이 든다. 실제 메모리 한도가 작다면 배열 타입이나 언어를 바꾸거나 질의 수에 맞춰 다른 알고리즘을 선택한다.

거리(가중치 없는 간선 수)는 d(a)+d(b)-2d(LCA(a,b))로 계산한다. 위 코드의 3과 6은 깊이 각각 2와 3, LCA 0의 깊이는 0이므로 거리 5이다.

## 5. 실전에서 실패하는 조건과 검증

이 테이블은 고정된 루트 트리를 가정한다. 간선 추가·삭제나 루트 변경 후 오래된 테이블을 사용하면 잘못된 결과가 나올 수 있다. DAG나 일반 그래프에서도 같은 정의를 그대로 적용할 수 없다. 동적 구조가 필요하면 갱신 비용과 다른 자료구조를 검토한다.

배포 전 작은 랜덤 트리를 여러 개 만들고 모든 노드 쌍에 대해 부모 포인터 기반의 단순 알고리즘과 결과를 대조한다. 그 뒤 일자형·별형·균형 트리에서 전처리 시간, 질의 중앙값, 사용 메모리를 별도로 측정한다. 전처리 시간이 절약하는 전체 질의 시간을 넘는다면 단순 방법이 더 경제적이다.



## 6. 무작위 트리에서 LCA 정답을 자동 비교하기

작은 케이스의 단순 구현은 느려도 신뢰할 수 있는 기준값을 제공한다. 위 LCA 클래스를 같은 파일에 저장한 뒤 아래 코드를 추가한다. 임의로 생성하는 트리의 v번 노드는 0부터 v−1 사이 부모 하나를 가지므로 항상 연결되어 있고 사이클이 없다.

![깊이 차이를 이진수로 분해](/assets/images/editorial/algorithm-binary-lifting-lowest-common-ancestor-deep-dive.svg)

*depth 13 → 0 → 8 + 4 + 1 → 3회 테이블 조회*

~~~python
import random
rng=random.Random(31)
checks=0
for n in range(1,31):
    parent=[0]+[rng.randrange(v) for v in range(1,n)]
    model=LCA(n,[(v,parent[v]) for v in range(1,n)])
    for a in range(n):
        ancestors={a}
        x=a
        while x:
            x=parent[x]
            ancestors.add(x)
        for b in range(n):
            y=b
            while y not in ancestors:
                y=parent[y]
            assert model.query(a,b)==y
            checks+=1
print("LCA checks:",checks)
~~~

예상 출력 9,455건(1²+…+30²). LCA의 루트를 바꾸고 싶다면 기존 테이블로 lca(a,b), lca(a,r), lca(b,r) 세 후보 중 기존 루트에서 가장 깊은 조상을 선택할 수도 있다. 다만 실제 간선 변경은 기존 테이블을 무효화한다. 깊이 차이를 낮은 비트부터 올린 뒤 두 정점의 공통 조상 바로 아래까지 동시에 올리는 불변식이 핵심이다.

## 더 읽기

- [Carnegie Mellon University: LCA tutorial](https://www.contest.cs.cmu.edu/295/s20/tutorials/lca.mark)
- [이전 알고리즘 글: 구간 스케줄링](/algorithm/interval-scheduling-earliest-finish/)