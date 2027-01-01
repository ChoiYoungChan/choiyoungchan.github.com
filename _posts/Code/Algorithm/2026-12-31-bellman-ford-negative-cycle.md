---
title: "[Algorithm] Bellman-Ford 알고리즘: 음수 간선과 음수 사이클 검출"
excerpt: "간선 완화와 경로 길이 불변식으로 Bellman-Ford를 이해하고 Python 예제에서 음수 사이클을 검출합니다."
categories:
  - Algorithm
tags:
  - Algorithm
  - Graph
  - Shortest Path
  - Bellman-Ford
  - Python
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 03:40:00 +0900
permalink: /algorithm/bellman-ford-negative-cycle/
---

## 다익스트라만으로는 해결되지 않는 최단 경로

정점 A에서 B까지 비용이 2이고, A에서 C까지 비용이 5이며, C에서 B까지 비용이 -10인 그래프를 생각해 보자. B를 비용 2로 확정하는 일반적인 다익스트라 방식은 실제 최단 경로 A→C→B의 비용 -5를 놓칠 수 있다.

Bellman-Ford는 음수 가중치가 있는 그래프에서도 시작점에서 도달 가능한 음수 사이클이 없으면 최단 거리를 구할 수 있다.

## 1. 완화(relaxation)

간선 u→v의 가중치가 w일 때, 현재 거리가 dist[u]+w보다 크면 dist[v]를 낮춘다.

`dist[v] = min(dist[v], dist[u] + w)`

시작점에만 거리 0을 두고 나머지는 무한대로 초기화한다. 각 라운드에서 모든 간선을 살피면 최소한 간선 수가 라운드 수 이하인 모든 경로를 고려한다. 음수 사이클이 없는 최단 단순 경로는 최대 V-1개 간선을 사용하므로 V-1회 완화면 충분하다.

## 2. 구현

```python
from math import inf

def bellman_ford(n, edges, start):
    dist = [inf] * n
    dist[start] = 0

    for _ in range(n - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] != inf and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                updated = True
        if not updated:
            break

    negative_cycle = any(
        dist[u] != inf and dist[u] + w < dist[v]
        for u, v, w in edges
    )
    return dist, negative_cycle

edges = [(0, 1, 2), (0, 2, 5), (2, 1, -10)]
assert bellman_ford(3, edges, 0) == ([0, -5, 5], False)

# 1→2→1의 합이 -1인 사이클
assert bellman_ford(3, [(0, 1, 1), (1, 2, 2), (2, 1, -3)], 0)[1]
# 시작점에서 도달하지 못하는 음수 사이클은 검출 대상이 아니다.
assert not bellman_ford(3, [(1, 2, -2), (2, 1, 1)], 0)[1]
```

이 구현은 음수 사이클 여부를 반환하지만 사이클 때문에 영향받는 각 정점을 분류하지는 않는다. 음수 사이클이 발견되면 반환된 거리 전체를 무조건 유효한 최단 거리라고 사용하면 안 된다.

## 3. 음수 사이클의 의미

사이클의 가중치 합이 음수라면 같은 사이클을 반복할 때마다 경로 비용이 감소한다. 시작점에서 그 사이클에 도달할 수 있고 또 목적지로 이동할 수 있다면 유한 최단 비용은 존재하지 않는다.

V-1회 완화 후에도 개선되는 간선의 도착 정점에서 그래프 탐색을 시작하면, 영향을 받는 모든 후속 정점을 파악할 수 있다. 그 정점들의 거리는 음의 무한대로 표현할 수 있다. 그래프 전체의 음수 사이클을 찾으려면 모든 정점에 비용 0으로 연결되는 가상의 시작점을 사용한다.

## 4. 복잡도와 선택 기준

- 시간 O(VE): 최대 V-1회 모든 간선 검사.
- 거리 배열 O(V), 입력 간선 목록 O(E).
- 변경 없는 라운드에서 조기 종료 가능.
- 음수 간선이 없으면 일반적으로 우선순위 큐 기반 다익스트라가 더 적합하다.
- DAG라면 음수 간선이 있어도 위상 정렬 기반 최단 경로를 O(V+E)로 계산할 수 있다.

## 5. 검증 전략

무작위 소형 그래프에서 Floyd-Warshall과 결과를 비교하되 음수 사이클이 없는 경우만 유한 거리 비교에 사용한다. 연결되지 않은 정점, 중복 간선, 가중치 0, 시작점의 자기 루프를 추가한다. 정수 가중치라면 Python의 임의 정밀도 정수 덕분에 정수 오버플로가 없지만, 다른 언어에서는 INF와 가중치 합을 계산하기 전에 명시적인 범위 검사를 해야 한다.


![도달 가능한 음수 사이클과 그 이후 정점에만 -∞가 적용된다.](/assets/images/editorial/algorithm-bellman-ford-negative-cycle-deep-dive.svg)

*도달 가능한 음수 사이클과 그 이후 정점에만 -∞가 적용된다.*

## 6. 영향받은 정점까지 구분하는 확장

음수 사이클이 있다고 모든 목적지의 최단 비용이 무한히 감소하는 것은 아니다. 예를 들어 정점 4가 시작점에서 직접 비용 8로 도달 가능하지만 사이클에서 4로 향하는 경로가 없다면 비용 8은 유효하다. 기존 bellman_ford 결과를 활용해 영향을 받는 정점만 표시한다.

~~~python
from collections import deque
def affected_vertices(n, edges, start):
    dist, _ = bellman_ford(n, edges, start)
    adjacency = [[] for _ in range(n)]
    seeds = set()
    for u,v,w in edges:
        adjacency[u].append(v)
        if dist[u] != inf and dist[u]+w < dist[v]:
            seeds.add(v)
    queue = deque(seeds)
    while queue:
        u = queue.popleft()
        for v in adjacency[u]:
            if v not in seeds:
                seeds.add(v)
                queue.append(v)
    for v in seeds:
        dist[v] = -inf
    return dist
edges = [(0,1,1),(1,2,2),(2,1,-3),(2,3,5),(0,4,8)]
assert affected_vertices(6, edges, 0)==[0,-inf,-inf,-inf,8,inf]
~~~

거리의 세 상태는 유한값(정상 최단 거리), +∞(도달 불가), −∞(하한이 없음)이다. 자기 루프의 가중치가 음수면 즉시 해당 정점이 영향을 받는다. 이 확장은 기존 O(VE)에 O(V+E) 탐색을 추가하며, 별도의 전체 그래프 순환 검사로 바꾸지 않는다. 입력 edges를 여러 번 순회하므로 generator인 경우 먼저 list로 변환하거나 알고리즘 계약에서 재순회 가능함을 명시한다.

## 참고 자료

- [MIT OpenCourseWare 6.006: Bellman-Ford](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/resources/lecture-17-bellman-ford/)
- [Bellman, On a routing problem (1958)](https://doi.org/10.1090/qam/102435)