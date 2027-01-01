---
layout: single
lang: en
locale: en-US
title: "Sliding window for the shortest qualifying subarray: conditions for an O(n) two-pointer algorithm"
excerpt: "Solve a nonnegative subarray sum problem and analyze a counterexample with negative values."
description: "Solve a nonnegative subarray sum problem and analyze a counterexample with negative values."
permalink: /en/algorithm/sliding-window-minimum-subarray/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## How expensive is examining every contiguous range?

Find the shortest contiguous subarray of an array of length n whose sum is at least target. There are O(n²) candidate start/end pairs. If every element is nonnegative, a sliding window solves the problem in O(n).

## 1. Expand, then shrink while feasible

Move the right pointer and add its value. While the sum is at least target, record the length and remove the left element, advancing left.

```python
def min_subarray(target: int, nums: list[int]) -> int:
    if target <= 0 or any(x < 0 for x in nums):
        raise ValueError("positive target and nonnegative values required")

    left = 0
    total = 0
    best = len(nums) + 1

    for right, value in enumerate(nums):
        total += value
        while total >= target:
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1

    return 0 if best > len(nums) else best

assert min_subarray(7, [2, 3, 1, 2, 4, 3]) == 2
assert min_subarray(5, [0, 1, 1]) == 0
assert min_subarray(1, [0, 1, 0]) == 1
```

Although while is nested within for, both pointers only advance. Each element enters and leaves the window at most once. Total time O(n), extra space O(1) apart from the input.

## 2. Why negative elements break this rule

For [1, −1, 5] and target=5, the sum at the rightmost element is 5. Removing the first element lowers it to 4, so shrinking stops. Removing −1 would instead reveal the optimal single-element [5]. The assumption that removing a left element can only reduce the sum has failed.

For general signed data, use a different algorithm, such as prefix sums and a monotone deque. Adding an arbitrary special case to the sliding window is not a complete solution.

## 3. Randomized comparison with a naive reference

```python
import random

def slow(target, a):
    best = len(a) + 1
    for i in range(len(a)):
        total = 0
        for j in range(i, len(a)):
            total += a[j]
            if total >= target:
                best = min(best, j - i + 1)
    return 0 if best > len(a) else best

rng = random.Random(42)
for _ in range(1000):
    a = [rng.randrange(6) for _ in range(rng.randrange(20))]
    target = rng.randrange(1, 30)
    assert min_subarray(target, a) == slow(target, a)
```

Use the previous function together with this script. A seeded random test compares optimized results with exhaustive subarray enumeration. It detects boundary errors, while separate fixed-input benchmarks of multiple sizes test performance.

## 4. Applications and constraints

This pattern is useful for finding a minimum continuous time interval containing a threshold of accumulated events. Before applying it to financial quantities, refunds, or cancellation data, verify that signed values do not break monotonicity. Input constraints and invariants matter more than an algorithm's name.

## References

- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [Python 공식 문서: timeit](https://docs.python.org/3/library/timeit.html)
