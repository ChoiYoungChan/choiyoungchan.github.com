---
layout: single
lang: en
locale: en-US
title: "Parametric search: find the minimum feasible capacity with binary search"
excerpt: "Use a monotone feasibility predicate, binary-search bounds, and O(n log S) complexity."
description: "Use a monotone feasibility predicate, binary-search bounds, and O(n log S) complexity."
permalink: /en/algorithm/parametric-search-minimum-capacity/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Can we binary-search unsorted data?

Suppose products must be transported in order within D days, with one load per day. Products cannot be split or reordered. Find the minimum daily capacity.

The search domain is the capacity, not the product array. If capacity C is feasible, every larger capacity is feasible as well. The key is a monotone predicate transitioning from false to true.

## 1. Feasibility in O(n)

Greedily pack as many products as possible into each day, then start another day. With positive weights and fixed ordering this minimizes the number of days.

```python
def minimum_capacity(weights: list[int], days: int) -> int:
    if not weights or days < 1 or any(w <= 0 for w in weights):
        raise ValueError("positive weights and days required")

    def feasible(capacity: int) -> bool:
        if max_weight > capacity:
            return False
        used_days, load = 1, 0
        for weight in weights:
            if load + weight > capacity:
                used_days += 1
                load = 0
            load += weight
            if used_days > days:
                return False
        return True

    max_weight = max(weights)
    low, high = max_weight, sum(weights)
    while low < high:
        mid = low + (high - low) // 2
        if feasible(mid):
            high = mid
        else:
            low = mid + 1
    return low

assert minimum_capacity([1, 2, 3, 4, 5], 3) == 6
assert minimum_capacity([2, 8, 4], 1) == 14
assert minimum_capacity([2, 8, 4], 3) == 8
```

For [1, 2, 3, 4, 5], capacity 6 allows [1, 2, 3], [4], [5]. Capacity 5 requires at least four days.

## 2. Binary-search invariant

The minimum feasible capacity is always in [low, high]. A capacity below the heaviest item is impossible; the sum of weights is sufficient for one day. If mid is feasible, set high=mid; otherwise low=mid+1. The interval shrinks until the two endpoints agree.

Each predicate evaluation costs O(n). If the initial interval has size S, worst-case time is O(n log S), auxiliary space O(1).

## 3. Why the greedy rule is correct

Packing a maximal feasible prefix leaves the smallest remaining suffix. No alternative plan for that day can legally transport more of that same prefix. Repeat this argument for each next day to obtain the minimum days. If products may be reordered or day-specific capacities differ, the same predicate need not be valid. Nonmonotone rules such as capacity-dependent constraints can invalidate binary search entirely.

## 4. Verification

For small arrays, exhaustively test integer capacities from max weight to total weight and compare the first feasible result to the binary-search answer. Include single items, equal weights, more days than items, and invalid inputs. In fixed-width languages, guard sum and midpoint computations against overflow.

## References

- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [Python bisect: binary-search boundaries](https://docs.python.org/3/library/bisect.html)
