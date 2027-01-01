---
layout: single
lang: en
locale: en-US
title: "Monotonic queue: sliding-window maximum in O(n)"
excerpt: "Use an index deque with decreasing values, expire old indices, and verify amortized complexity."
description: "Use an index deque with decreasing values, expire old indices, and verify amortized complexity."
permalink: /en/data-structure/monotonic-queue-sliding-window-maximum/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:18:50 +0900
last_modified_at: 2027-01-01
---

## Avoid recomputing each window maximum
For a window of length k sliding across an array, running max each time costs O(nk). Maintaining a deque of increasing candidate indices with decreasing corresponding values allows O(n) computation.

## 1. Python implementation
```python
from collections import deque

def sliding_max(a, k):
    if not 1 <= k <= len(a):
        raise ValueError("invalid window size")
    candidates = deque()
    result = []

    for i, value in enumerate(a):
        while candidates and candidates[0] <= i - k:
            candidates.popleft()

        while candidates and a[candidates[-1]] <= value:
            candidates.pop()

        candidates.append(i)

        if i >= k - 1:
            result.append(a[candidates[0]])

    return result

assert sliding_max([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3,3,5,5,6,7]
assert sliding_max([2, 2, 2], 2) == [2,2]
assert sliding_max([4, 1, 0], 1) == [4,1,0]
```

## 2. Why smaller candidates can be discarded
If a later value v is at least as large as earlier u, u can never be needed as the maximum while v is present. Since u expires first, discarding it permanently cannot lose a future maximum. Indices rather than values identify expiry even for duplicates. The example retains the most recent equal value.

Track a window of size 3 over [1, 3, -1, -3, 5]. At 3, candidate 1 is removed; after -1 the maximum is 3. At -3, 3 remains within the window. When 5 arrives it dominates all remaining candidates, so the sequence of maxima is 3,3,5.

## 3. Amortized complexity
Each index is appended once and removed from either end at most once. A single iteration may remove many candidates, but total removals are at most n. Thus time is O(n), auxiliary deque space O(k), and output length n-k+1.

## 4. Random verification and uses
```python
import random
rng = random.Random(42)
for _ in range(1000):
    a = [rng.randrange(-20, 21) for _ in range(rng.randrange(1, 50))]
    k = rng.randrange(1, len(a) + 1)
    expected = [max(a[i:i+k]) for i in range(len(a)-k+1)]
    assert sliding_max(a, k) == expected
```
Reverse the comparison for sliding minima. Use count-based windows for recent sensor samples; for time-based windows, expire using timestamps rather than index count and account for out-of-order data. A monotonic queue cannot directly compute a median or arbitrary quantile, which requires structures that preserve order statistics.

## References

- [Python collections.deque](https://docs.python.org/3/library/collections.html#collections.deque)
- [Lemire, Streaming Maximum-Minimum Filter Using No More than Three Comparisons per Element (2006)](https://arxiv.org/abs/cs/0610046)
