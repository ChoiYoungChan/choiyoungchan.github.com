---
layout: single
lang: en
locale: en-US
title: "Python function parameters: multiple inputs, *args, **kwargs and defaults"
excerpt: "Pass two or three arguments, collect variable arguments and design safe defaults."
description: "Pass two or three arguments, collect variable arguments and design safe defaults."
permalink: /en/python/twothreeparam/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## Parameters make functions reusable

Parameters describe the inputs a function accepts; arguments are the actual values passed at a call.

## 1. Two and three parameters

### Two parameters

```python
def add(a, b):
    """Add two numbers."""
    return a + b

result = add(5, 3)
print(result)  # Output: 8
```

### Three parameters

```python
def calculate_average(a, b, c):
    """Average three numbers."""
    return (a + b + c) / 3

average = calculate_average(10, 20, 30)
print(average)  # Output: 20.0
```

Specify a meaningful parameter name and ensure the number and order of arguments match.

## 2. Variable arguments

### *args

*args captures additional positional arguments as a tuple.

```python
def sum_all(*args):
    """Sum all arguments."""
    total = 0
    for num in args:
        total += num
    return total

result1 = sum_all(1, 2, 3)
result2 = sum_all(1, 2, 3, 4, 5)
print(result1)  # Output: 6
print(result2)  # Output: 15
```

An empty tuple is allowed; this function returns zero when no arguments are passed.

### **kwargs

**kwargs captures additional named arguments in a dictionary.

```python
def print_info(**kwargs):
    """Display keyword arguments."""
    for key, value in kwargs.items():
        print(f"{key}: {value}")

print_info(name="John", age=30, city="New York")
```

Keys are keyword names; their values may be any object. Prefer documented names or explicit parameters when the interface is fixed.

## 3. Default arguments

```python
def greet(name, message="Hello!"):
    """Print a greeting."""
    print(f"{name}, {message}")

greet("Alice")  # Output: Alice, Hello!
greet("Bob", "Nice to meet you!")  # Output: Bob, Nice to meet you!
```

The message is used only when the second argument is omitted. A default is evaluated at function definition time. Using a mutable list as a default shares it across calls.

```python
def add_tag(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags

assert add_tag("a") == ["a"]
assert add_tag("b") == ["b"]
```

## 4. Parameter order and type contracts

Parameters can be positional-only (before /), positional-or-keyword, variadic positional, keyword-only (after *), and variadic keywords. Defaulted positional parameters follow required positional parameters. Type hints help readers and static analysis but do not enforce types at runtime.

## 5. Practice

Call calculate_average with keywords, then use sum_all(*[1, 2, 3]) and print_info(**{"name": "Alice"}). Verify what happens if a required argument is missing. Use explicit keyword-only arguments for settings that would otherwise be ambiguous.

## Reference

- [Python defining functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
