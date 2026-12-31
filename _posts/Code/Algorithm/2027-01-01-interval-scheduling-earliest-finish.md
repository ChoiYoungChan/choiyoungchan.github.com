---
title: "[Algorithm] Interval Scheduling: 종료 시간이 빠른 작업을 선택하는 탐욕 알고리즘"
excerpt: "겹치지 않는 작업의 최대 개수 문제를 종료 시간 기준으로 해결하고 교환 논증과 가중치 반례를 분석합니다."
categories:
  - Algorithm
tags:
  - Algorithm
  - Greedy
  - Interval Scheduling
  - Scheduling
  - Python
toc: true
toc_sticky: true
date: 2027-01-01 00:09:07 +0900
last_modified_at: 2027-01-01 00:09:07 +0900
permalink: /algorithm/interval-scheduling-earliest-finish/
---

## 회의실 하나에 최대한 많은 요청을 배정한다면?

회의 요청마다 시작 시간과 종료 시간이 정해져 있고, 하나의 회의실에서 겹치지 않는 최대 개수의 회의를 선택해야 한다. 시작이 빠른 순서 또는 소요 시간이 짧은 순서가 항상 최적인 것은 아니다.

구간을 반열린 구간 [start,end)로 표현하면 앞 작업의 종료 시각과 다음 작업의 시작 시각이 같은 경우도 선택 가능하다. 모든 작업의 가치가 동일할 때는 가장 일찍 끝나는 작업부터 선택하면 최적해를 얻을 수 있다.

## 1. Python 구현

```python
def schedule(intervals):
    if any(start >= end for start, end in intervals):
        raise ValueError("positive interval duration required")

    chosen = []
    last_end = None
    for start, end in sorted(intervals, key=lambda x: (x[1], x[0])):
        if last_end is None or start >= last_end:
            chosen.append((start, end))
            last_end = end
    return chosen

jobs = [(1, 4), (2, 3), (3, 5), (5, 7), (4, 8)]
result = schedule(jobs)
assert result == [(2, 3), (3, 5), (5, 7)]
```

정렬 O(n log n), 한 번의 스캔 O(n)으로 전체 시간은 O(n log n)이다. 이미 종료 시간이 정렬되어 있다면 스캔만 필요하다. Python sorted는 별도 배열을 만들고 결과 저장에도 공간이 필요하다.

## 2. 교환 논증

가장 일찍 끝나는 구간을 g라 하고 어떤 최적해의 첫 구간을 o라고 두자. g의 종료 시각은 o의 종료 시각보다 늦지 않다.

따라서 최적해에서 o를 g로 교환해도 뒤에 선택된 구간과 겹치지 않으며 선택한 개수는 그대로 유지된다. 즉, g를 첫 번째로 선택하는 최적해가 적어도 하나는 존재한다.

g 뒤에 배정 가능한 나머지 구간으로 같은 논리를 반복하면 탐욕 선택 전체가 최적이다.

## 3. 가중치가 다르면 생기는 반례

| 작업 | 시간 | 이익 |
| --- | --- | ---: |
| A | [0,2) | 1 |
| B | [2,4) | 1 |
| C | [0,4) | 10 |

개수 최대화에서는 A와 B를 선택해 두 개를 처리하는 것이 맞다. 이익 최대화가 목적이라면 C를 선택해 이익 10을 얻는 편이 더 좋다. Weighted interval scheduling에는 종료 시간 정렬 후 동적 계획법을 활용한다.

## 4. 무작위 입력 검증

구간이 적을 때 모든 부분집합을 검사해 최대 가능한 개수를 계산하고 탐욕 결과의 개수와 비교한다. 시작 또는 종료 시간이 같은 경우, 한 구간이 다른 구간을 완전히 포함하는 경우, 맞닿는 구간을 넣는다.

실제 일정에는 준비 시간, 교대 인력, 여러 자원, 우선순위가 포함될 수 있다. 모델링된 제약이 달라지면 탐욕 알고리즘이 그대로 최적이라는 보장을 유지할 수 없다.

## 참고 자료

- [MIT OpenCourseWare 6.046J: Design and Analysis of Algorithms](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/)
- [Python sorted](https://docs.python.org/3/library/functions.html#sorted)
