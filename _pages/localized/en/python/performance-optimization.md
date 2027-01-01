---
layout: single
lang: en
locale: en-US
title: "Python performance optimization: measure algorithms, loops, memory and profile results"
excerpt: "Choose structures and algorithms, use generators wisely, and profile reproducible workloads before optimizing."
description: "Choose structures and algorithms, use generators wisely, and profile reproducible workloads before optimizing."
permalink: /en/python/performance-optimization/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Optimize a measured bottleneck

Performance optimization improves runtime or resource use, potentially reducing server cost and latency. Start with a representative workload and correctness baseline rather than indiscriminately rewriting code.

## 1. Algorithms and data structures

Consider time and space complexity. Repeated membership checks in a long list cost O(n) each; sets and dictionaries offer average O(1) lookup at a memory and construction cost.

## 2. Reduce repeated work

```python
# Explicit loop
result = []
for i in range(1000000):
    result.append(i * 2)

# Alternative
result = [i * 2 for i in range(1000000)]
```

A comprehension often reduces Python bytecode overhead versus a manual append loop in CPython. Measure with timeit; do not assume it always wins.

Function calls carry overhead, but using lambda does not remove that overhead. Avoid repeated invariant calculations and prefer clear named functions over unnecessary inline code.

## 3. Built-ins and libraries

Built-ins such as sum, map and filter can be useful; functools.reduce is available when appropriate. NumPy and pandas may implement vectorized operations in compiled code, but data conversion and small input overhead can dominate.

## 4. Memory

```python
# Explicit loop
result = [i * 2 for i in range(1000000)]

# Alternative
result = (i * 2 for i in range(1000000))  # Generator expression
```

The list materializes every result; the generator creates values as consumed. Comparing construction time alone is misleading. Consume both for equivalent work, for example sum(...), when benchmarking. For files, iterate rows or consider memory mapping.

## 5. Profiling tools

Use cProfile for call statistics, line_profiler for line-level timing, and memory_profiler for memory behavior. These tools add observation overhead.

### cProfile

```python
import cProfile

def my_function():
    # Code to profile
    return sum(i * 2 for i in range(100_000))

cProfile.run('my_function()')
```

### line_profiler

Install python -m pip install line_profiler; save the following in line_demo.py and run kernprof -l -v line_demo.py.

```python
@profile
def my_function():
    # Code to profile
    return sum(i * 2 for i in range(100_000))

my_function()
```

### memory_profiler

Install python -m pip install memory_profiler; save to memory_demo.py and run python -m memory_profiler memory_demo.py.

```python
@profile
def my_function():
    # Code to analyze for memory
    return [i * 2 for i in range(100_000)]

my_function()
```

## 6. Practical acceptance

Measure identical input and output requirements, several runs and peak memory. Confirm the same results, consider throughput and latency distributions, and document the trade-off. Optimization must not introduce regressions.

## References

- [Python profiling](https://docs.python.org/3/library/profile.html)
- [Python timeit](https://docs.python.org/3/library/timeit.html)
