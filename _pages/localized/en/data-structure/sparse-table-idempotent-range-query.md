---
layout: single
lang: en
locale: en-US
title: "Sparse table: O(1) static range minima with idempotent operations"
excerpt: "Build power-of-two range tables, derive the two overlapping-block query, test against brute force and compare segment trees."
description: "Build power-of-two range tables, derive the two overlapping-block query, test against brute force and compare segment trees."
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /en/data-structure/sparse-table-idempotent-range-query/
---

Suppose an immutable sensor log receives thousands of range-minimum requests. Scanning each interval repeatedly can be costly. A sparse table is suitable for static data and operations such as minimum, maximum or GCD, where duplicate elements do not change the result.

![Build power-of-two range tables, derive the two overlapping-block query, test against brute force and compare segment trees.](/assets/images/coding/2027-01-02-sparse-table-idempotent-range-query-en.svg)

## 1. Preprocessing recurrence

T[k][i] denotes the minimum of the length-2^k interval starting at i. T[0][i]=A[i], and for k≥1, T[k][i]=min(T[k-1][i], T[k-1][i+2^(k-1)]). Merge two adjacent intervals from the previous row. Each row has n-2^k+1 valid starting positions.

For query [l,r], set m=r-l+1, k=floor(log₂ m), p=2^k. The intervals [l,l+p-1] and [r-p+1,r] cover the whole query, possibly overlapping. Idempotence, min(x,x)=x, means the overlap does not matter. The answer is min(T[k][l], T[k][r-p+1]). Sum is not idempotent: x+x≠x, so the same lookup would double-count the overlap.

## 2. Python implementation and exhaustive tests

Use inclusive endpoints and integer bit_length instead of floating-point logarithms. Verify all 21 intervals of a six-element array against linear min.

```python
class SparseMin:
    def __init__(self, values):
        if not values:
            raise ValueError("empty input")
        self.n = len(values)
        self.table = [list(values)]
        k = 1
        while 1 << k <= self.n:
            half = 1 << (k - 1)
            prev = self.table[-1]
            self.table.append([
                min(prev[i], prev[i + half])
                for i in range(self.n - (1 << k) + 1)
            ])
            k += 1

    def query(self, left, right):
        # Inclusive endpoints
        if not 0 <= left <= right < self.n:
            raise IndexError("invalid range")
        k = (right - left + 1).bit_length() - 1
        size = 1 << k
        row = self.table[k]
        return min(row[left], row[right - size + 1])

a = [7, 3, 8, -2, 4, 6]
rmq = SparseMin(a)
for l in range(len(a)):
    for r in range(l, len(a)):
        assert rmq.query(l, r) == min(a[l:r + 1])
print(rmq.query(1, 4), rmq.query(0, 0))
```

**Expected output**

```text
-2 7
```

## 3. Compare data structures

| Method | Build | Query | Point update |
|---|---|---|---|
| Linear scan | O(1) | O(m) | O(1) |
| Sparse table | O(n log n) | O(1) | Generally rebuild |
| Segment tree | O(n) | O(log n) | O(log n) |

The sparse table requires O(n log n) memory and amortizes preprocessing over many queries. A segment tree handles frequent updates or associative non-idempotent operations such as sum. Measure real memory usage, including Python list references, for the data scale.

## 4. Production tests and applications

- Cover singleton and power-of-two intervals, the whole array, duplicates, negative values and invalid indices.
- Generate random arrays, then compare 1,000 queries with a brute-force implementation.
- Evaluate rebuild cost if new readings frequently invalidate the snapshot.
- For static snapshots of sensor logs, repeated minima or maxima queries can be inexpensive after preprocessing.

Idempotence is essential for the overlapping-block technique. Prefer prefix sums or a segment tree for non-idempotent range sums.

## References

- [Data Structure / Sparse Table](https://cp-algorithms.com/data_structures/sparse-table.html)
