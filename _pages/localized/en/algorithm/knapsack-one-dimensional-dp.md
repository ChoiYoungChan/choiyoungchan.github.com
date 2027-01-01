---
layout: single
lang: en
locale: en-US
title: "0/1 knapsack with one-dimensional DP: why capacities must be updated backward"
excerpt: "Derive the recurrence, optimize storage to O(W), and verify the forward-update counterexample."
description: "Derive the recurrence, optimize storage to O(W), and verify the forward-update counterexample."
permalink: /en/algorithm/knapsack-one-dimensional-dp/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:16:02 +0900
last_modified_at: 2027-01-01
---

## Maximize value under a capacity limit

Item i has weight w_i and value v_i, and the knapsack has capacity W. Choose each item at most once to maximize total value at weight at most W. Greedily choosing light items or highest value-to-weight ratios does not guarantee an optimum for 0/1 knapsack, unlike the fractional version.

## 1. Define the state

dp[i][c] is the maximum value attainable from the first i items with capacity c.

```text
dp[i][c] = dp[i-1][c]                        (c < w_i)
dp[i][c] = max(dp[i-1][c],
               dp[i-1][c-w_i] + v_i)         (c ≥ w_i)
```

Choose the better of skipping the current item and taking it once with an earlier-row solution. The initial values are zero because an empty subset is allowed.

## 2. Optimize to one-dimensional storage

```python
def knapsack(items, capacity):
    if capacity < 0 or any(w <= 0 for w, _ in items):
        raise ValueError("invalid capacity or item weight")
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for c in range(capacity, weight - 1, -1):
            dp[c] = max(dp[c], dp[c - weight] + value)
    return dp[capacity]

assert knapsack([(2, 3), (3, 4), (4, 5)], 5) == 7
assert knapsack([(2, 3)], 4) == 3
assert knapsack([], 5) == 0
```

Descending capacities ensure dp[c-weight] has not yet been updated for the current item. It thus represents the previous row, and a single item cannot be taken twice.

## 3. Counterexample for ascending capacities

Take one item of weight 2 and value 3, capacity 4. Updating upward writes dp[2]=3 and later dp[4]=dp[2]+3=6. This illegally uses the item twice. In unbounded knapsack, repeated selection is allowed and ascending updates can be appropriate for positive weights. Loop direction follows the problem contract.

## 4. Complexity and limitations

Time O(nW), optimized space O(W). Since W can be exponentially large relative to its binary encoding, this is pseudo-polynomial, not polynomial in input bit length. For very large capacity but small nonnegative integer values, consider value-based DP. To reconstruct selected items, maintain a two-dimensional table or appropriate reconstruction metadata.

## 5. Verification

For few items, enumerate all subsets and compare the best value within capacity to the DP result. Include overweight items, zero capacity, negative values and multiple optimal subsets. The code rejects nonpositive weights, so zero-weight variants require their own specified treatment.

## References

- [MIT OpenCourseWare 6.006: Dynamic Programming](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [MIT OpenCourseWare 6.046J: Design and Analysis of Algorithms](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/)
