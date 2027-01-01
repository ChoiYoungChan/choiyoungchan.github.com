---
layout: single
lang: en
locale: en-US
title: "Python map(): lazy transformations across one or more iterables"
excerpt: "Transform, combine and extract data using map, custom functions, lambda and comparisons with comprehensions."
description: "Transform, combine and extract data using map, custom functions, lambda and comparisons with comprehensions."
permalink: /en/python/map/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## What map does

map(function, iterable, ...) applies a callable to items from one or more iterables. In Python 3 it returns an iterator that evaluates lazily. Convert it to a list or tuple only if you need materialized results.

## 1. Examples

### Square every element

```python
numbers = [1, 2, 3, 4, 5]
squared_numbers = list(map(lambda x: x ** 2, numbers))
print(squared_numbers)  # Output: [1, 4, 9, 16, 25]
```

### Add corresponding values

```python
list1 = [1, 2, 3]
list2 = [4, 5, 6]
summed_list = list(map(lambda x, y: x + y, list1, list2))
print(summed_list)  # Output: [5, 7, 9]
```

With multiple inputs map stops at the shortest iterable by default. When lengths must match, validate them or use zip(strict=True) in Python 3.10+.

### Convert strings to integers

```python
str_numbers = ["1", "2", "3", "4", "5"]
int_numbers = list(map(int, str_numbers))
print(int_numbers)  # Output: [1, 2, 3, 4, 5]
```

Invalid values raise ValueError when consumed, not when mapping is created.

## 2. Applications

### Named function

```python
def multiply_by_two(x):
    return x * 2

numbers = [1, 2, 3, 4, 5]
multiplied_numbers = list(map(multiply_by_two, numbers))
print(multiplied_numbers)  # Output: [2, 4, 6, 8, 10]
```

### Conditional expression

```python
numbers = [1, 2, 3, 4, 5]
result = list(map(lambda x: "even" if x % 2 == 0 else "odd", numbers))
print(result)  # Output: ['odd', 'even', 'odd', 'even', 'odd']
```

### Extract a field from records

```python
data = [{"name": "Alice", "age": 25}, {"name": "Bob", "age": 30}, {"name": "Charlie", "age": 35}]
names = list(map(lambda x: x["name"], data))
print(names)  # Output: ['Alice', 'Bob', 'Charlie']
```

Missing keys raise KeyError; choose an explicit missing-value policy.

## 3. Compare to comprehensions

map returns an iterator; a list comprehension returns a list. A comprehension uses an expression whereas map accepts a callable. Comprehensions can process multiple sequences with zip:

```python
assert [a + b for a, b in zip([1, 2], [3, 4])] == [4, 6]
```

A generator expression is lazy like map. Choose the most readable form instead of assuming one is always faster.

## 4. Practice

Create one map object and consume it twice; the second list is empty. Compare using a malformed integer string and unequal input lengths. For complex transformations, prefer a named function with unit tests.

## Reference

- [Python map](https://docs.python.org/3/library/functions.html#map)
