---
layout: single
lang: en
locale: en-US
title: "Python loops: for, while, itertools.repeat and list comprehensions"
excerpt: "Learn iterable traversal, condition loops, repeated values, break and continue, and concise collections."
description: "Learn iterable traversal, condition loops, repeated values, break and continue, and concise collections."
permalink: /en/python/repeat/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## Automate repetitive work

Python provides loops for different tasks. Choose based on whether you have an iterable, a condition, or repeated values.

## 1. for: iterate over an iterable

```python
my_list = [1, 2, 3, 4, 5]

for item in my_list:
    print(item)
```

range() produces numbers without building an entire list.

```python
for i in range(5):
    print(i)  # Print 0 through 4
```

## 2. while: repeat while a condition holds

```python
count = 0
while count < 5:
    print(count)
    count += 1
```

Ensure the condition eventually changes or provide a deliberate exit path. Otherwise the loop may never stop.

## 3. itertools.repeat

repeat(value, count) produces the same value count times; omitting count creates an infinite iterator.

```python
import itertools

# Create an iterator repeating 5 three times
repeated_values = itertools.repeat(5, 3)

for value in repeated_values:
    print(value)  # Print 5 three times

# Create an infinite iterator repeating 'hello'
infinite_repeater = itertools.repeat('hello')

# Use break to control repetition
count = 0
for value in infinite_repeater:
    print(value)
    count += 1
    if count >= 3:
        break
```

It is memory efficient but repeats references to the same object, not independent copies. Avoid list(repeat(value)) without a limit.

## 4. break and continue

break exits the current loop. continue skips the remaining body and starts the next iteration.

```python
for i in range(10):
    if i == 5:
        break  # Exit at i == 5
    print(i)

for i in range(10):
    if i % 2 == 0:
        continue  # Skip even values
    print(i)  # Print only odd values
```

For nested loops, break only exits the innermost one.

## 5. List comprehensions

```python
squares = [x**2 for x in range(5)]
print(squares)  # [0, 1, 4, 9, 16]
```

Use a condition to select values:

```python
even_squares = [x**2 for x in range(10) if x % 2 == 0]
print(even_squares)  # [0, 4, 16, 36, 64]
```

A comprehension produces a list immediately; a generator expression produces values lazily.

## 6. Choose and verify

Use for when iterating over data, while when termination depends on a changing condition, and repeat for lazy repeated values. Test empty input, a count of zero, and early termination. Avoid changing a collection while iterating it unless its behavior is explicitly understood.

## Reference

- [Python control flow](https://docs.python.org/3/tutorial/controlflow.html)
- [itertools.repeat](https://docs.python.org/3/library/itertools.html#itertools.repeat)
