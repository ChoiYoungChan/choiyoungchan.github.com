---
title: "[Data Structure] Union-Find와 Path Compression: 연결 여부를 빠르게 관리하는 자료구조"
excerpt: "Disjoint Set Union의 parent, union by size, 경로 압축 및 상각 시간 복잡도를 Python으로 검증합니다."
categories:
  - Data Structure
tags:
  - Data Structure
  - Union Find
  - DSU
  - Path Compression
  - Graph
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2026-12-31
permalink: /data-structure/union-find-path-compression/
---

## 정점이 연결될 때마다 그래프 전체를 다시 탐색할 필요가 없다

네트워크에서 링크가 하나씩 추가되고 두 장비가 같은 연결 요소에 속하는지 반복적으로 확인한다고 가정하자. 매번 BFS를 실행하면 비용이 커진다. 연결 요소가 합쳐지기만 하는 문제에는 Union-Find 또는 Disjoint Set Union(DSU)이 적합하다.

각 정점은 부모 포인터를 가지며, 루트가 연결 요소의 대표이다. find는 대표를 찾고 union은 두 집합의 대표를 합친다.

## 1. 구현

```python
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, x):
        if not 0 <= x < len(self.parent):
            raise IndexError(x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)

d = DSU(5)
assert d.union(0, 1)
assert d.union(1, 2)
assert d.connected(0, 2)
assert not d.connected(0, 3)
assert not d.union(2, 0)
assert d.components == 3
```

find에서 현재 정점의 부모를 그 부모의 부모로 변경하는 방식은 path halving으로 경로를 단축한다. union에서 작은 집합을 큰 집합 아래 연결하는 union by size도 트리 깊이 증가를 제한한다.

## 2. 복잡도

union by size만 적용하면 원소가 더 큰 트리 아래 연결될 때마다 해당 트리 크기가 최소 두 배로 증가하므로 깊이는 O(log n)으로 제한된다. 효율적인 경로 압축 계열 기법과 결합하면 일련의 연산에 대한 상각 비용은 O(α(n)) 수준이다. α는 역 아커만 함수로 실용적인 n에서 매우 느리게 증가한다.

이는 각각의 연산이 항상 최악 상수 시간이라는 뜻은 아니다. 연산열 전체에 대한 상각 분석이다. 자료구조의 공간은 n개의 parent와 size 배열에 대해 O(n)이다.

## 3. 그래프에서 순환 확인하기

무방향 그래프의 간선을 순차적으로 추가하면서 두 정점이 이미 연결되어 있다면 새 간선은 순환을 형성한다. 위 예제의 union은 이미 같은 집합이면 False를 반환한다. Kruskal 최소 신장 트리 알고리즘에서 가중치 오름차순 간선을 처리하고 union 성공 간선만 선택하는 데 활용된다.

방향 그래프의 순환 검출에는 동일한 DSU 방식이 일반적으로 성립하지 않는다. 또 한 번 합친 연결 요소를 단순히 split할 수 없으므로 간선이 계속 삭제되는 문제는 다른 자료구조나 offline dynamic connectivity 같은 별도 알고리즘이 필요하다.

## 4. 검증 전략

- 고립 정점은 자신의 루트를 반환하는지 검사.
- 동일한 두 정점을 여러 번 합쳐도 집합 수가 감소하지 않는지 검사.
- 모든 간선을 추가한 뒤 임의의 정점 쌍 연결성을 BFS 기준 결과와 비교.
- 연속된 union으로 생성한 트리에서 find 호출 전후 부모 경로 길이를 비교.

실무에서 대표 정점의 번호 자체가 외부 식별자라는 가정도 피한다. union 순서에 따라 대표는 달라질 수 있고 DSU의 목적은 루트 값의 동일성을 검사하는 것이다.

## 참고 자료

- [Tarjan, Efficiency of a Good But Not Linear Set Union Algorithm (1975)](https://doi.org/10.1145/321879.321884)
- [Princeton Algorithms: Union-Find](https://algs4.cs.princeton.edu/15uf/)
