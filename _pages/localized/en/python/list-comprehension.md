---
layout: single
lang: en
locale: en-US
title: "Python list comprehensions: transform, filter and flatten data efficiently"
excerpt: "Learn list, dict and set comprehensions, conditional expressions, generators and performance trade-offs."
description: "Learn list, dict and set comprehensions, conditional expressions, generators and performance trade-offs."
permalink: /en/python/list-comprehension/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-02-06
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Build collections with comprehensions

A list comprehension combines iteration and optional filtering into an expression, often improving readability and reducing overhead compared with a manual append loop.

## 1. Syntax

```text
[expression for item in iterable if condition]
```

expression generates the output item; iterable supplies input; condition optionally filters input.

## 2. Basic examples

### Squaring

```python
numbers = [1, 2, 3, 4, 5]
squared_numbers = [x ** 2 for x in numbers]
print(squared_numbers)  # Output: [1, 4, 9, 16, 25]
```

### Filter even numbers

```python
numbers = [1, 2, 3, 4, 5, 6]
even_numbers = [x for x in numbers if x % 2 == 0]
print(even_numbers)  # Output: [2, 4, 6]
```

### Convert words to uppercase

```python
words = ["apple", "banana", "cherry"]
upper_words = [word.upper() for word in words]
print(upper_words)  # Output: ['APPLE', 'BANANA', 'CHERRY']
```

### Flatten nested lists

```python
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
flattened_matrix = [num for row in matrix for num in row]
print(flattened_matrix)  # Output: [1, 2, 3, 4, 5, 6, 7, 8, 9]
```

The for clauses are ordered the same way as nested loops.

## 3. More forms

### Conditional output, not filtering

```python
numbers = [1, 2, 3, 4, 5]
result = ["even" if x % 2 == 0 else "odd" for x in numbers]
print(result)  # Output: ['odd', 'even', 'odd', 'even', 'odd']
```

An if/else expression before for chooses the output, whereas if after for filters elements.

### Dictionary comprehension

```python
numbers = [1, 2, 3, 4, 5]
squared_dict = {x: x ** 2 for x in numbers}
print(squared_dict)  # Output: {1: 1, 2: 4, 3: 9, 4: 16, 5: 25}
```

### Set comprehension

```python
numbers = [1, 2, 2, 3, 3, 3]
unique_numbers = {x for x in numbers}
print(unique_numbers)  # Output: {1, 2, 3}
```

Set display order is not a contract.

### Generator expression

```python
numbers = [1, 2, 3, 4, 5]
squared_generator = (x ** 2 for x in numbers)
print(squared_generator)  # Output: <generator object <genexpr> at 0x...>

for num in squared_generator:
    print(num)  # Output: 1, 4, 9, 16, 25
```

Generator addresses vary; only consumption yields values.

## 4. Performance and memory

```python
# Explicit loop
result = []
for x in range(1000000):
    result.append(x ** 2)

# Alternative
result = [x ** 2 for x in range(1000000)]
```

Comprehensions can be faster, but measure the particular workload rather than guaranteeing a speedup. Move invariant calculations outside the expression. Generators avoid storing every output; a consumed generator cannot be restarted.

## 5. Readability

Avoid complex nested comprehensions with side effects. A normal loop can express several decisions more clearly. Measure with equivalent input and output; if only a total is required, sum(x ** 2 for x in values) avoids materializing a list.

## Reference

- [Python list comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions)
