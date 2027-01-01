---
layout: single
lang: en
locale: en-US
title: "Segment tree: dynamic range minimum queries and point updates"
excerpt: "Implement an iterative segment tree with associative operations and half-open query ranges."
description: "Implement an iterative segment tree with associative operations and half-open query ranges."
permalink: /en/data-structure/segment-tree-range-minimum/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:12:06 +0900
last_modified_at: 2027-01-01
---

## Range minimum queries over changing data
Suppose sensor measurements must be updated while querying minima over time ranges. Scanning each interval costs O(n). Prefix sums use an inverse operation, but prefix minima cannot be subtracted to recover a range minimum. A segment tree divides the array into intervals and stores aggregates, supporting associative operations with an identity.

## 1. Iterative implementation
Positive infinity is the identity for min. Pad the number of leaves to the next power of two.
```python
from math import inf

class MinTree:
    def __init__(self, a):
        if not a:
            raise ValueError("nonempty array required")
        self.n = len(a)
        self.size = 1
        while self.size < self.n:
            self.size *= 2
        self.tree = [inf] * (2 * self.size)
        self.tree[self.size:self.size + self.n] = a
        for i in range(self.size - 1, 0, -1):
            self.tree[i] = min(self.tree[2*i], self.tree[2*i+1])

    def update(self, i, value):
        if not 0 <= i < self.n:
            raise IndexError(i)
        p = i + self.size
        self.tree[p] = value
        p //= 2
        while p:
            self.tree[p] = min(self.tree[2*p], self.tree[2*p+1])
            p //= 2

    def query(self, left, right):
        # [left, right), empty range returns the identity
        if not 0 <= left <= right <= self.n:
            raise IndexError((left, right))
        left += self.size
        right += self.size
        answer = inf
        while left < right:
            if left & 1:
                answer = min(answer, self.tree[left])
                left += 1
            if right & 1:
                right -= 1
                answer = min(answer, self.tree[right])
            left //= 2
            right //= 2
        return answer

tree = MinTree([7, 2, 9, 4, 6])
assert tree.query(1, 4) == 2
tree.update(1, 10)
assert tree.query(1, 4) == 4
assert tree.query(2, 2) == inf
```
Queries use the half-open interval [left,right). If either boundary does not fit a complete parent segment, consume that node first and move the remaining interval upward. The nodes consumed are disjoint and cover exactly the requested range. For an empty range return the identity.

## 2. Complexity
The padded leaf count is at least n and less than 2n (n>0). Building and storage are O(n). Updates travel from leaf to root in O(log n). Queries handle at most two boundary segments per depth, also O(log n). For sums use identity zero. Associative but noncommutative operations such as matrix multiplication require distinct left and right accumulators so operand order is preserved.

## 3. Verify and choose the structure
Compare random updates and queries to min(a[l:r]) with infinity for empty intervals. Test endpoints, empty range, non-power-of-two lengths and a one-element array. For point updates this tree is sufficient; adding or assigning entire intervals requires auxiliary techniques such as lazy propagation. For static range minima consider a sparse table. For invertible sum queries with only point changes, Fenwick trees usually consume less memory.

## References

- [MIT OpenCourseWare 6.851: Advanced Data Structures](https://ocw.mit.edu/courses/6-851-advanced-data-structures-spring-2012/)
- [AtCoder Library: Segtree 공식 문서](https://atcoder.github.io/ac-library/production/document_en/segtree.html)
