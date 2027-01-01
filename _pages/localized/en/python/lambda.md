---
layout: single
lang: en
locale: en-US
title: "Python lambda functions: concise expressions with map, filter and sorted"
excerpt: "Use anonymous one-expression functions for calculations, transformations, predicates and sort keys."
description: "Use anonymous one-expression functions for calculations, transformations, predicates and sort keys."
permalink: /en/python/lambda/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## What is lambda?

lambda creates an anonymous function from a single expression. It is useful for short operations passed to other functions.

## 1. Syntax

```text
lambda parameters: expression
```

The expression becomes the return value. A lambda can be split over source lines inside parentheses, but its body must remain one expression.

## 2. Examples

### Addition

```python
add = lambda x, y: x + y
print(add(3, 5))  # Output: 8
```

### Squaring

```python
square = lambda x: x ** 2
print(square(4))  # Output: 16
```

### Join strings

```python
combine = lambda s1, s2: s1 + " " + s2
print(combine("Hello", "World"))  # Output: Hello World
```

Assigning a lambda to a name demonstrates syntax, but a named def is generally better for reuse.

## 3. Higher-order functions

### map()

map applies a function lazily to each element.

```python
numbers = [1, 2, 3, 4, 5]
squared_numbers = list(map(lambda x: x ** 2, numbers))
print(squared_numbers)  # Output: [1, 4, 9, 16, 25]
```

### filter()

filter retains items for which the predicate is truthy; it returns an iterator.

```python
numbers = [1, 2, 3, 4, 5, 6]
even_numbers = list(filter(lambda x: x % 2 == 0, numbers))
print(even_numbers)  # Output: [2, 4, 6]
```

### sorted()

A key function extracts a comparison key; sorted creates a new list.

```python
students = [("Alice", 80), ("Bob", 90), ("Charlie", 70)]
sorted_students = sorted(students, key=lambda student: student[1])
print(sorted_students)  # Output: [('Charlie', 70), ('Alice', 80), ('Bob', 90)]
```

For these simple examples, comprehensions are often equally clear.

## 4. Important limitation: late binding

```python
funcs = [lambda i=i: i for i in range(3)]
assert [f() for f in funcs] == [0, 1, 2]
```

Capturing i through a default parameter fixes its current value. Without it, closures can all reference the loop's final binding.

## 5. Conclusion

Prefer def for complex or named logic, and lambda for short callbacks that remain readable. Test a sort with duplicate keys to confirm Python's stable ordering.

## Reference

- [Python lambda expressions](https://docs.python.org/3/reference/expressions.html#lambdas)
