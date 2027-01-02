---
title: "[Algorithm] Kosaraju 강한 연결 요소와 Condensation DAG"
excerpt: "방향 그래프의 강한 연결 요소를 종료 순서와 역방향 그래프 두 번 탐색으로 계산하고 DAG 축약을 구현한다."
description: "방향 그래프의 강한 연결 요소를 종료 순서와 역방향 그래프 두 번 탐색으로 계산하고 DAG 축약을 구현한다."
categories:
  - "Algorithm"
tags:
  - "Algorithm"
  - "Strongly Connected Components"
  - "Kosaraju"
  - "Graph"
  - "Python"
toc: true
toc_sticky: true
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /algorithm/kosaraju-scc-condensation-dag/
---

모듈 A가 B를 의존하고 B도 A를 의존하면 두 모듈은 서로 영향을 주는 순환 집합이 된다. 위상 정렬은 순환이 나타났다는 사실을 확인할 수 있지만, 어떤 정점들이 하나의 순환적 집단으로 묶이는지 알려주지는 않는다. 강한 연결 요소(SCC)는 상호 도달 가능한 최대 정점 집합이다.

![방향 그래프의 강한 연결 요소를 종료 순서와 역방향 그래프 두 번 탐색으로 계산하고 DAG 축약을 구현한다.](/assets/images/coding/2027-01-02-kosaraju-scc-condensation-dag-ko.svg)

## 1. 종료 순서와 역방향 그래프

방향 그래프 G에서 DFS를 하면서 정점의 탐색이 끝나는 순서로 기록한다. 간선 u→v를 v→u로 뒤집은 그래프 Gᵀ를 만든다. 첫 DFS의 종료 순서가 큰 정점부터 Gᵀ에서 DFS를 수행하고, 이미 할당된 정점은 건너뛴다. 두 번째 DFS에서 방문한 정점들이 한 SCC를 이룬다.

왜 이것이 성립할까? SCC를 정점 하나씩으로 축약한 그래프에는 방향 사이클이 존재할 수 없다. 사이클이 있다면 그 위의 모든 SCC가 서로 도달 가능해 하나로 합쳐져야 하기 때문이다. 축약 DAG에 서로 다른 SCC C→D의 간선이 있다면 첫 탐색에서 max finish(C)>max finish(D)이다. C에서 D로 먼저 탐색하면 D가 먼저 종료되고, D부터 탐색했더라도 D는 C에 도달할 수 없어 먼저 종료된다. 따라서 종료 시간이 가장 큰 미할당 SCC는 원래 DAG에서 아직 할당되지 않은 정점으로부터 들어오는 간선이 없는 집합이다. 역방향 그래프에서 밖으로 도망갈 수 없으므로 두 번째 DFS가 정확히 하나의 SCC를 방문한다.

## 2. 반복형 DFS 구현

Python 3으로 실행한다. 재귀 깊이 제한을 피하기 위해 (정점, 이웃 iterator) 스택을 유지하여 실제 재귀 DFS의 종료 순서를 재현한다. 첫 탐색에서 발견 순서가 아닌 종료 순서를 기록하는 것이 핵심이다.

```python
def scc(n, edges):
    g = [[] for _ in range(n)]
    gt = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v)
        gt[v].append(u)

    seen = [False] * n
    order = []
    for start in range(n):
        if seen[start]:
            continue
        seen[start] = True
        stack = [(start, iter(g[start]))]
        while stack:
            u, neighbors = stack[-1]
            v = next(neighbors, None)
            if v is None:
                order.append(u)
                stack.pop()
            elif not seen[v]:
                seen[v] = True
                stack.append((v, iter(g[v])))

    component = [-1] * n
    groups = []
    for start in reversed(order):
        if component[start] != -1:
            continue
        index = len(groups)
        group = []
        stack = [start]
        component[start] = index
        while stack:
            u = stack.pop()
            group.append(u)
            for v in gt[u]:
                if component[v] == -1:
                    component[v] = index
                    stack.append(v)
        groups.append(sorted(group))

    dag = {(component[u], component[v]) for u, v in edges
           if component[u] != component[v]}
    return groups, dag

edges = [(0, 1), (1, 0), (1, 2), (2, 3),
         (3, 4), (4, 2), (4, 5)]
groups, dag = scc(6, edges)
assert groups == [[0, 1], [2, 3, 4], [5]]
assert dag == {(0, 1), (1, 2)}
print(groups, sorted(dag))
```

**예상 출력**

```text
[[0, 1], [2, 3, 4], [5]] [(0, 1), (1, 2)]
```

## 3. 복잡도와 축약 간선

각 정점과 간선을 최대 상수 번 방문하므로 알고리즘의 탐색 시간은 O(V+E)이며 역방향 인접 리스트와 상태 배열로 O(V+E) 공간이 필요하다. 이 예제는 보기 좋은 결과를 위해 각 그룹을 sorted하므로 그 출력 정렬 비용 O(V log V)가 최악의 경우 추가된다. 필요 없다면 정렬을 제거한다.

축약 간선은 서로 다른 component 번호를 연결하는 원래 그래프 간선이다. set으로 중복을 제거하고, 이 DAG를 위상 정렬하면 순환적 의존 집합들을 단위로 처리 순서를 선택할 수 있다. 그룹 번호 자체는 구현과 탐색 순서에 따라 달라질 수 있으므로 외부 저장소의 안정적인 그룹 식별자로는 부적절하다.

## 4. 테스트와 실무 적용

- 간선이 없는 그래프는 모든 정점이 각각 하나의 SCC이다.
- 단방향 사슬은 SCC가 각각 하나이고, 하나의 방향 사이클은 모든 정점을 포함하는 SCC를 갖는다.
- 자기 루프와 중복 간선을 추가해도 분할은 변하지 않는다.
- 분리된 그래프와 빈 그래프를 포함해 모든 정점이 정확히 한 번 할당되는지 확인한다.

모듈 의존성 분석, 빌드 그래프의 순환적 그룹 탐색, 교착 상태 후보 분류에서 유용하다. 단, 상호 의존성이 발견되었다는 사실만으로 모든 시스템의 실제 교착을 의미하지는 않는다.

## 참고 자료

- [Algorithm / Strongly Connected Components](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.kosaraju_strongly_connected_components.html)
