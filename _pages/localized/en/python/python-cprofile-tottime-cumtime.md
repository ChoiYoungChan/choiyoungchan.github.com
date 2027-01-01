---
layout: single
lang: en
locale: en-US
title: "Find Python performance bottlenecks with cProfile: tottime vs cumtime"
excerpt: "Interpret call counts and profiling time, then verify a real optimization with timeit."
description: "Interpret call counts and profiling time, then verify a real optimization with timeit."
permalink: /en/python/python-cprofile-tottime-cumtime/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:06:15 +0900
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Measure slow code instead of guessing

A slow-looking function may actually spend its time in child calls, repeated I/O or excessive invocation counts. cProfile collects function-call statistics, while pstats helps sort them.

## 1. Reproduce a performance problem

This code repeatedly looks up SKUs in a product list.

```python
# profile_demo.py
import cProfile
import pstats

def find(items, sku):
    for key, price in items:
        if key == sku:
            return price
    raise KeyError(sku)

def report(items, orders):
    return sum(find(items, sku) for sku in orders)

items = [(i, 1 + i % 10) for i in range(3000)]
orders = list(range(3000))

profiler = cProfile.Profile()
profiler.enable()
answer = report(items, orders)
profiler.disable()

pstats.Stats(profiler).sort_stats("cumulative").print_stats(10)
```

find performs worst-case O(n) lookup, repeated for m orders, giving O(nm) time.

## 2. Interpret the table

| Column | Meaning |
|---|---|
| ncalls | Calls, with primitive calls distinguished for recursion |
| tottime | Time in the function excluding child calls |
| cumtime | Time in the function and child calls |
| percall | Corresponding time divided by relevant call count |

High cumulative time in report does not necessarily mean report's own work is slow. Inspect call relationships and functions such as find with high call counts and self time.

## 3. Optimize and validate correctness

```python
def report_indexed(items, orders):
    index = dict(items)
    return sum(index[sku] for sku in orders)

assert report(items, orders) == report_indexed(items, orders)

import timeit
old = timeit.repeat(lambda: report(items, orders), number=1, repeat=5)
new = timeit.repeat(lambda: report_indexed(items, orders), number=1, repeat=5)
print("old minimum:", min(old))
print("new minimum:", min(new))
```

A hash map gives average O(n+m) time for building and repeated lookup at O(n) extra memory. In real datasets with duplicate SKU keys, find returns the first value while dict retains the last; check uniqueness before changing the algorithm.

This benchmark compares unique inputs. Hardware and Python implementations differ, so do not promise particular timing numbers.

## 4. Profile real workloads

cProfile includes instrumentation overhead. Use it to identify bottleneck candidates, then compare final speed without the profiler. CPU calculations, disk access, external APIs and database waits need different metrics, such as DB request count and network latency.

Reproduce small, average and large inputs under identical conditions. Optimization is meaningful only when correctness is maintained.

### Practice

Increase input size while maintaining unique keys and compare growth trends rather than only one absolute time. Add a duplicate-SKU fixture to expose the semantic difference. Report the memory overhead of building the index alongside execution time.

## References

- [Python Profilers](https://docs.python.org/3/library/profile.html)
- [Python timeit](https://docs.python.org/3/library/timeit.html)
