---
layout: single
lang: en
locale: en-US
title: "Interval scheduling: greedy selection by earliest finish time"
excerpt: "Solve the maximum number of nonoverlapping jobs using an exchange argument and examine the weighted counterexample."
description: "Solve the maximum number of nonoverlapping jobs using an exchange argument and examine the weighted counterexample."
permalink: /en/algorithm/interval-scheduling-earliest-finish/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:09:07 +0900
last_modified_at: 2027-01-01 11:32:34 +0900
---

## How many meetings can fit in one room?

Each request has a fixed start and finish. Choose the maximum number of nonoverlapping meetings for one room. Sorting by earliest start or shortest duration is not always optimal. Representing intervals as half-open [start,end) permits a meeting to start at the instant another ends. If all jobs have equal value, choosing by earliest finish gives an optimum.

## 1. Python implementation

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

Sorting costs O(n log n), scanning O(n), so the total is O(n log n). If already sorted by finish, only scanning is needed. Python sorted constructs a new list; the output also uses space. The example expects a reusable list of intervals.

## 2. Exchange argument

Let g be the earliest-finishing interval and o the first interval in an optimal solution. g finishes no later than o. Replacing o with g does not create overlap with later selected intervals and keeps the same cardinality. Thus there is at least one optimum starting with g. Repeating the argument with intervals compatible with g proves the greedy algorithm.

## 3. Counterexample for different weights

| Job | Interval | Profit |
|---|---|---:|
| A | [0,2) | 1 |
| B | [2,4) | 1 |
| C | [0,4) | 10 |

Selecting A and B maximizes the number of jobs. For profit maximization, C gives a better profit of 10. Weighted interval scheduling can be solved by dynamic programming after sorting by finish.

## 4. Randomized verification

For small inputs, enumerate subsets to find the true maximum and compare counts. Include intervals sharing start/end times, nested intervals, and touching endpoints.

Real scheduling can include setup time, shifts, multiple resources and priorities. If modeled constraints differ, the greedy algorithm is not necessarily optimal.

## References

- [MIT OCW 6.046J Design and Analysis of Algorithms](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/)
- [Python sorted](https://docs.python.org/3/library/functions.html#sorted)
