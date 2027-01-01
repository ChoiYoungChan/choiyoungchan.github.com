---
title: "[Algorithm] Floyd-Warshall: 모든 정점 쌍 최단 경로와 음수 사이클 이해하기"
excerpt: "중간 정점 집합을 확장하는 dynamic programming 점화식, O(V³) 복잡도 및 음수 사이클의 영향을 검증합니다."
categories:
  - Algorithm
tags:
  - Algorithm
  - Floyd Warshall
  - Dynamic Programming
  - Graph
  - Python
toc: true
toc_sticky: true
date: 2027-01-01 00:41:31 +0900
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /algorithm/floyd-warshall-all-pairs-shortest-path/
---

## 시작점 하나가 아니라 모든 정점 사이의 거리가 필요하다면?

도로망이나 장비 연결 그래프에서 모든 정점 쌍의 최단 거리를 반복 조회해야 할 수 있다. 정점이 비교적 적고 간선이 많다면 Floyd-Warshall을 사용할 수 있다. 음수 간선을 허용하지만 음수 사이클의 영향은 별도로 처리해야 한다.

## 1. 동적 계획법 점화식

D^(k)[i][j]를 중간 정점으로 0부터 k까지 허용했을 때의 i→j 최소 경로 비용이라고 하자.

```text
D^(k)[i][j] = min(D^(k-1)[i][j],
                  D^(k-1)[i][k] + D^(k-1)[k][j])
```

최적 경로는 정점 k를 사용하지 않거나, i→k와 k→j로 분해 가능하다는 관찰에서 출발한다. 음수 사이클이 없으면 최단 단순 경로를 고려할 수 있고 반복 경로를 제거할 수 있다.

## 2. 구현

```python
from math import inf

def floyd_warshall(n, edges):
    d = [[inf] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)

    for k in range(n):
        for i in range(n):
            if d[i][k] == inf:
                continue
            for j in range(n):
                if d[k][j] != inf:
                    d[i][j] = min(d[i][j], d[i][k] + d[k][j])

    # 음수 사이클에서 도달하는 쌍은 유한 최단 경로가 없다.
    negative = [k for k in range(n) if d[k][k] < 0]
    affected = [
        (i, j)
        for i in range(n)
        for j in range(n)
        if any(d[i][k] != inf and d[k][j] != inf for k in negative)
    ]
    for i, j in affected:
        d[i][j] = -inf
    return d

d = floyd_warshall(3, [(0, 1, 4), (1, 2, -2), (0, 2, 8)])
assert d[0][2] == 2
assert d[2][0] == inf

bad = floyd_warshall(4, [(0, 1, 1), (1, 2, -3), (2, 1, 1)])
assert bad[0][2] == -inf
assert bad[3][3] == 0
```

중복 간선은 최솟값으로 초기화한다. k 반복문이 가장 바깥쪽에 있다는 점이 중요하다. k는 허용한 중간 정점의 범위를 표현하므로 임의로 반복 순서를 바꾸면 동적 계획법 불변식이 깨질 수 있다.

## 3. 음수 사이클 검출

대각 원소 d[k][k]는 정점 k에서 자신으로 돌아오는 비용이다. 이 값이 음수라면 음수 사이클의 영향이 존재한다. 위 구현은 i→k와 k→j가 모두 도달 가능한 경우 i→j 결과를 -inf로 표현한다.

단순히 그래프에 음수 사이클이 있다는 이유로 모든 정점 쌍의 최단 거리가 사라지는 것은 아니다. 사이클을 경유할 수 없는 쌍은 별도로 유지된다.

## 4. 시간과 공간

기본 알고리즘 시간 O(V³), 거리 행렬 공간 O(V²)이다. 위 영향 쌍 검사 역시 최악 O(V³)이며 affected 목록은 O(V²)다. 큰 희소 그래프에서는 여러 번의 다익스트라 또는 Johnson 알고리즘 등을 검토한다.

경로 자체가 필요하면 거리뿐 아니라 다음 정점 또는 선행 정점을 저장하는 행렬을 유지한다. 영향을 받는 음수 사이클 경로는 유한 경로 복원 대상이 아니다.

## 5. 검증

작은 무작위 그래프에서 음수 사이클이 없는 조건으로 시작점을 바꿔 Bellman-Ford를 실행해 각 행과 비교한다. 연결되지 않은 정점, 평행 간선, 0 가중치, 음수 자기 루프 및 사이클의 영향을 받지 않는 연결 요소를 포함한다.



![최단 경로 — 0 → 1 (4) — 1 → 2 (−2) — 0 → 2 비용 2](/assets/images/editorial/floyd-warshall-all-pairs-shortest-path-deep-dive.svg)

*최단 경로 개념도 (설명용).* 

## 6. 실제 최단 경로까지 복원하기

거리 2라는 숫자만으로는 어떤 정점을 통과해야 하는지 알 수 없다. 음수 사이클이 없는 경우 다음 행렬에 첫 번째 이동 정점을 기록한다. 0→2 직접 간선이 8이지만 0→1→2는 4−2=2이다.

~~~python
from math import inf
def shortest_path(n, edges, s, t):
    d = [[inf]*n for _ in range(n)]
    nxt = [[None]*n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
        nxt[i][i] = i
    for u,v,w in edges:
        if w < d[u][v]:
            d[u][v], nxt[u][v] = w, v
    for k in range(n):
        for i in range(n):
            for j in range(n):
                alt=d[i][k]+d[k][j]
                if alt < d[i][j]:
                    d[i][j], nxt[i][j] = alt, nxt[i][k]
    if any(d[k][k]<0 and d[s][k]!=inf and d[k][t]!=inf
           for k in range(n)):
        raise ValueError("path affected by negative cycle")
    if nxt[s][t] is None:
        return inf, []
    path=[s]
    while s!=t:
        s=nxt[s][t]
        path.append(s)
    return d[path[0]][t], path

assert shortest_path(3, [(0,1,4),(1,2,-2),(0,2,8)],0,2)==(2,[0,1,2])
assert shortest_path(3, [],0,2)==(inf,[])
try:
    shortest_path(3,[(0,1,1),(1,1,-1),(1,2,1)],0,2)
except ValueError:
    pass
else:
    raise AssertionError("negative cycle")
~~~

경로 행렬도 O(V²) 공간이 추가되며, 1만 정점이면 거리 값만 1억 개다. 8바이트 double 배열로도 약 800MB이고 Python 객체나 별도 경로 행렬은 추가 비용을 요구한다. 밀집도와 질의 횟수를 고려해 알고리즘을 선택한다. 입력이 비음수·희소 그래프이고 특정 몇 개 출발지만 필요하다면 Dijkstra가 더 좋은 선택일 수 있다.

## 참고 자료

- [Floyd, Algorithm 97: Shortest Path (1962)](https://doi.org/10.1145/367766.368168)
- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
