---
layout: single
lang: en
locale: en-US
title: "Python heaps and priority queues with heapq"
excerpt: "Create min-heaps, push, pop, peek, perform heap sorting and emulate max-heaps."
description: "Create min-heaps, push, pop, peek, perform heap sorting and emulate max-heaps."
permalink: /en/python/heap/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Heap properties

A binary heap is a complete binary tree represented conveniently by a list. A min-heap's parent is no greater than its children; a max-heap reverses the relationship. The root therefore exposes an extremum efficiently, but the full list is not sorted.

## 1. Use heapq

### Build a heap

```python
import heapq

heap = []
heapq.heapify(heap)
```

heapify builds a heap in linear time from any list.

### Push

```python
heapq.heappush(heap, 4)
heapq.heappush(heap, 1)
heapq.heappush(heap, 7)
heapq.heappush(heap, 3)
```

### Pop

```python
min_value = heapq.heappop(heap)
print(min_value)  # Output: 1
```

### Inspect the minimum

```python
min_value = heap[0]
print(min_value)  # Output: 3
```

Push and pop take O(log n); peeking is O(1). Popping or indexing an empty heap raises IndexError.

## 2. Heap sorting

```python
def heap_sort(arr):
    heapq.heapify(arr)
    sorted_arr = []
    while arr:
        sorted_arr.append(heapq.heappop(arr))
    return sorted_arr

arr = [4, 1, 7, 3, 8, 5]
sorted_arr = heap_sort(arr)
print(sorted_arr)  # Output: [1, 3, 4, 5, 7, 8]
```

This heap-based sort takes O(n log n), mutates and consumes its input, and returns a new list. Call with arr.copy() if the original must remain. It is not an in-place heapsort implementation.

## 3. Max-heap

Traditionally heapq exposed min-heap operations. Negate numeric priorities to retrieve the largest first.

```python
max_heap = []
heapq.heapify(max_heap)

heapq.heappush(max_heap, -4)
heapq.heappush(max_heap, -1)
heapq.heappush(max_heap, -7)

max_value = -heapq.heappop(max_heap)
print(max_value)  # Output: 7
```

Python 3.14 also provides max-heap APIs; use the version-appropriate approach. Tie-breaking for tasks can use tuples of (priority, sequence_number, task), preventing incomparable tasks from being compared for equal priorities.

## 4. Practice

Push priorities in arbitrary order and pop all of them. Verify the sequence against sorted(). Check that a heap containing duplicate priorities keeps every item. For top-k queries, retain a bounded heap rather than sorting every record when appropriate.

## Reference

- [Python heapq](https://docs.python.org/3/library/heapq.html)
