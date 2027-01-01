---
layout: single
lang: en
locale: en-US
title: "Fenwick tree: dynamic prefix sums in logarithmic time"
excerpt: "Implement a Binary Indexed Tree with lowbit, point updates and randomized verification."
description: "Implement a Binary Indexed Tree with lowbit, point updates and randomized verification."
permalink: /en/data-structure/fenwick-tree-prefix-sum/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Why ordinary prefix sums are not enough
A prefix-sum array answers range sums in O(1), but changing one element may require O(n) subsequent prefix updates. For frequently changing inventory, transactions or event counts, a Fenwick tree provides O(log n) point updates and prefix queries with O(n) storage.

## 1. Lowbit and stored ranges
For one-based index i, lowbit(i)=i & -i is the value of its lowest set bit. tree[i] stores the sum of indices (i-lowbit(i), i]. For i=12 (binary 1100), lowbit=4, so tree[12] covers indices 9–12. prefix(13) reads index 13, then range 9–12 and then 1–8. These disjoint ranges compose the prefix.

## 2. Python implementation
```python
class Fenwick:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (self.n + 1)
        for i, value in enumerate(values, 1):
            self.add(i, value)

    def add(self, i, delta):
        if not 1 <= i <= self.n:
            raise IndexError(i)
        while i <= self.n:
            self.tree[i] += delta
            i += i & -i

    def prefix(self, i):
        if not 0 <= i <= self.n:
            raise IndexError(i)
        result = 0
        while i:
            result += self.tree[i]
            i -= i & -i
        return result

    def range_sum(self, left, right):
        if not 1 <= left <= right <= self.n:
            raise IndexError((left, right))
        return self.prefix(right) - self.prefix(left - 1)

values = [5, 3, 7, 1, 4]
bit = Fenwick(values)
assert bit.range_sum(2, 4) == 11

bit.add(3, -2)
assert bit.range_sum(2, 4) == 9
assert bit.prefix(5) == 18
```
Index zero would yield lowbit(0)=0 and cause an infinite update loop, so validate index bounds. To assign a new value rather than add a delta, store the existing value and add their difference.

## 3. Complexity and limitations
The constructor performs n updates and costs O(n log n). An O(n) construction can place every value in its node and propagate each node to i+lowbit(i), if the parent exists. Prefix queries clear one set bit per step, while updates move to parent ranges; each requires O(log n). Insertions and deletions shifting indices are not supported directly.
| Requirement | Structure |
|---|---|
| Static sums | Prefix sums |
| Point update + range sum | Fenwick tree |
| Range minima or general aggregates | Segment tree |
| Frequent order changes or insertion | Suitable balanced tree |

Range sum uses a difference of two prefixes; general min lacks such an inverse.

## 4. Randomized test
```python
import random

rng = random.Random(42)
a = [0] * 32
bit = Fenwick(a)
for _ in range(1000):
    i = rng.randrange(len(a))
    delta = rng.randrange(-10, 11)
    a[i] += delta
    bit.add(i + 1, delta)
    left = rng.randrange(len(a))
    right = rng.randrange(left, len(a))
    assert bit.range_sum(left + 1, right + 1) == sum(a[left:right + 1])
```
Compare against a naive implementation to detect off-by-one and negative-delta errors. Test first and last positions, prefix(0), and single-element intervals. When benchmarking, exclude the reference checks and compare identical operation sequences.

## References

- [Fenwick, A New Data Structure for Cumulative Frequency Tables (1994)](https://doi.org/10.1002/spe.4380240306)
