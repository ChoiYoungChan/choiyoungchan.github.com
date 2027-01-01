---
layout: single
lang: en
locale: en-US
title: "Python functions: definitions, return values, arguments and reusable code"
excerpt: "Learn function definition, calls, default and variable arguments, lambda and reusable calculations."
description: "Learn function definition, calls, default and variable arguments, lambda and reusable calculations."
permalink: /en/python/functun/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## Why write functions?

A function groups behavior, may receive inputs and can return a result. It reduces duplication, makes code readable, and provides clear units for modularity and tests.

## 1. Define and call

Use def, a name, parentheses, colon and indented body.

```python
def greet(name):
    """Print a greeting."""
    print(f"Hello, {name}!")
```

Call the function using parentheses with arguments.

```python
greet("Alice")  # Output: Hello, Alice!
greet("Bob")    # Output: Hello, Bob!
```

## 2. Parameters and return values

Parameters are the names listed in a definition; return sends a result to the caller. Without an explicit return value the function returns None.

```python
def add(a, b):
    """Add two numbers."""
    return a + b

result = add(3, 5)
print(result)  # Output: 8
```

```python
def multiply(a, b):
    """Multiply two numbers."""
    return a * b

result = multiply(4, 6)
print(result)  # Output: 24
```

## 3. Defaults

```python
def power(base, exponent=2):
    """Raise base to exponent."""
    return base ** exponent

print(power(3))    # Output: 9 (3 squared)
print(power(3, 3)) # Output: 27 (3 cubed)
```

Avoid mutable default values when the object should not persist between calls.

## 4. Variable arguments

*args is a tuple of extra positional arguments. **kwargs is a dictionary of extra named arguments.

```python
def sum_all(*args):
    """Sum all arguments."""
    total = 0
    for num in args:
        total += num
    return total

print(sum_all(1, 2, 3))     # Output: 6
print(sum_all(1, 2, 3, 4))  # Output: 10
```

```python
def print_info(**kwargs):
    """Display keyword arguments."""
    for key, value in kwargs.items():
        print(f"{key}: {value}")

print_info(name="John", age=30, city="New York")
```

## 5. Lambda

```python
add = lambda x, y: x + y
print(add(5, 7))  # Output: 12
```

This demonstrates a single-expression function. For a named reusable function prefer def.

## 6. Practical functions

### Calculator

```python
def calculate(a, b, operator):
    """Perform arithmetic."""
    if operator == "+":
        return a + b
    elif operator == "-":
        return a - b
    elif operator == "*":
        return a * b
    elif operator == "/":
        return a / b
    else:
        raise ValueError("Invalid operator")

print(calculate(10, 5, "+"))  # Output: 15
```

Raising an invalid-operator exception keeps the successful return type numeric. Division by zero also raises an exception; callers should handle expected errors.

### Reverse text

```python
def reverse_string(s):
    """Reverse a string."""
    return s[::-1]

print(reverse_string("hello"))  # Output: olleh
```

A slice with step -1 reverses code points, not necessarily complex Unicode grapheme clusters.

## 7. Practice

Write tests for every calculator operator, invalid operator and zero divisor. Distinguish print(), which sends text to output, from return, which conveys a value to the caller. Keep each function's responsibility clear.

## Reference

- [Python functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
