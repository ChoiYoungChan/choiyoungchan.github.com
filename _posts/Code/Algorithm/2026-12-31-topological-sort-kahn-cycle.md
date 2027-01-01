---
title: "[Algorithm] 위상 정렬과 순환 의존성 검출: Kahn 알고리즘"
excerpt: "DAG의 선행 조건을 진입 차수로 처리하는 Kahn 위상 정렬을 구현하고 빌드 의존성과 순환을 검증합니다."
categories:
  - Algorithm
tags:
  - Algorithm
  - Graph
  - Topological Sort
  - DAG
  - Python
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:10:00 +0900
permalink: /algorithm/topological-sort-kahn-cycle/
---

## 빌드 순서는 이름의 알파벳 순서가 아니다

라이브러리 A가 B에 의존하고 B가 C에 의존한다면 C→B→A 순서로 처리해야 한다. 작업을 노드, 선행 작업에서 후행 작업으로 가는 의존성을 방향 간선으로 표현하면 위상 정렬 문제로 바뀐다.

위상 정렬은 모든 간선 u→v에 대해 u가 v보다 먼저 등장하는 정점 순서이다. 방향 그래프에 순환이 없을 때만 존재하며 가능한 순서가 여러 개일 수도 있다.

## 1. Kahn 알고리즘

모든 정점의 진입 차수(indegree)를 계산한다. 진입 차수가 0인 정점을 큐에 넣고, 하나씩 꺼내 그 정점에서 나가는 간선을 제거한다. 제거 후 진입 차수가 0이 된 정점도 큐에 넣는다.

```python
from collections import deque

def topological_sort(n, edges):
    graph = [[] for _ in range(n)]
    indegree = [0] * n

    for u, v in edges:
        graph[u].append(v)
        indegree[v] += 1

    queue = deque(i for i in range(n) if indegree[i] == 0)
    order = []

    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)

    if len(order) != n:
        raise ValueError("cyclic dependency")
    return order
```

이 구현은 0부터 n-1까지의 유효한 정점 번호를 가정한다. 중복 간선은 진입 차수와 인접 리스트에 둘 다 반영되므로 두 번 제거된다. 실제 입력의 정점 번호와 중복 정책은 호출부에서 검증한다.

## 2. 예제와 반례

```python
edges = [(0, 2), (1, 2), (2, 3)]
order = topological_sort(4, edges)
position = {v: i for i, v in enumerate(order)}
assert all(position[u] < position[v] for u, v in edges)

try:
    topological_sort(3, [(0, 1), (1, 2), (2, 0)])
except ValueError:
    print("cycle detected")
else:
    raise AssertionError("cycle was not detected")
```

첫 그래프는 0과 1 중 어느 것을 먼저 해도 된다. 특정 순서 문자열 하나만 비교하는 테스트는 정상 결과를 실패로 판정할 수 있으므로 모든 간선의 순서 계약을 검사한다.

## 3. 순환이 있으면 왜 멈추는가?

순환에 포함된 정점은 그 순환 안의 적어도 하나의 선행 간선을 가진다. 큐에서 0인 정점만 선택하는 과정은 순환 자체를 제거할 수 없다. 따라서 큐가 비었는데 남은 정점이 존재한다면 순환이 존재한다.

반대로 DAG의 모든 비어 있지 않은 부분 그래프에는 진입 차수 0인 정점이 적어도 하나 있다. 그렇지 않다면 선행 정점을 계속 따라갈 때 유한한 정점 중 하나를 다시 방문해 순환이 생긴다.

주의할 점은 처리되지 않은 모든 정점이 반드시 순환의 일부는 아니라는 것이다. 순환에 의존하는 후속 작업도 처리되지 않을 수 있다. 정확한 순환 구성원을 찾으려면 strongly connected components 또는 DFS 기반 복원 알고리즘을 추가한다.

## 4. 복잡도와 활용

각 정점은 최대 한 번 큐에 들어가고 각 간선은 한 번 검사하므로 시간 O(V+E), 공간 O(V+E)다. 노드 번호가 작은 순서를 우선시해야 한다면 deque 대신 최소 힙을 사용해 O(E+V log V)의 결정적인 순서 정책을 적용할 수 있다.

- 빌드 시스템: 라이브러리와 실행 파일의 의존성.
- 배치 데이터 파이프라인: 원본 적재→변환→분석.
- 프로젝트 관리: 선행 작업이 완료되어야 후속 작업 실행.

위상 정렬은 실행 가능한 전체 순서를 제공하므로 실제 병렬 스케줄러에서는 진입 차수 0인 작업을 동시에 실행할 수 있다. 다만 공유 자원, 실패 처리, 동시 실행 제한은 위상 정렬 자체의 별도 설계 영역이다.


![진입 차수 0인 작업만 큐에 진입한다.](/assets/images/editorial/algorithm-topological-sort-kahn-cycle-deep-dive.svg)

*진입 차수 0인 작업만 큐에 진입한다.*

## 5. 임의 DAG로 검증하고 순환의 후속 정점 확인

선행 순서가 알려진 그래프를 무작위로 만들고 알고리즘이 반환한 순서에서 모든 간선이 만족되는지 검사한다. 다음은 기존 함수와 함께 실행한다.

~~~python
import random
rng=random.Random(42)
for n in range(1,26):
    for _ in range(20):
        vertices=list(range(n))
        rng.shuffle(vertices)
        edges=[(u,v) for i,u in enumerate(vertices)
               for v in vertices[i+1:] if rng.random()<.2]
        order=topological_sort(n,edges)
        positions={v:i for i,v in enumerate(order)}
        assert len(set(order))==n
        assert all(positions[u]<positions[v] for u,v in edges)
print("500 DAG tests passed")
~~~

A→B→A 순환과 B→C 간선이 있다고 하자. C는 순환 구성원이 아니지만 B가 제거되지 않기 때문에 처리할 수 없다. 사용자가 받아야 할 오류 보고는 "A/B가 순환, C는 영향 받음"으로 구분한다. 정확한 순환은 SCC를 이용해 크기가 2 이상인 컴포넌트와 자기 루프를 찾는다.

실제 빌드에서 서로 독립된 두 작업을 병렬 실행해도 후속 작업은 두 작업의 성공을 기다려야 한다. 단순히 큐에서 꺼낸 순간 진입 차수를 감소시키면 실행이 완료되지 않은 의존 작업이 시작될 수 있다. 스케줄러에서는 완료 이벤트를 받은 이후 차수를 갱신하고, 실패 상태를 따로 전파한다. Python graphlib.TopologicalSorter의 get_ready()/done() 조합이 이런 설계에 적합하다.

## 참고 자료

- [Python graphlib TopologicalSorter](https://docs.python.org/3/library/graphlib.html)
- [Kahn, Topological sorting of large networks (1962)](https://doi.org/10.1145/368996.369025)