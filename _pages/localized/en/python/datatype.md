---
layout: single
lang: en
locale: en-US
title: "Python data types: numbers, text, collections and conversion"
excerpt: "Understand numeric, string, boolean, None and collection types and conversion through executable examples."
description: "Understand numeric, string, boolean, None and collection types and conversion through executable examples."
permalink: /en/python/datatype/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Choose data types to match the problem

Python types determine which operations are supported. This guide classifies common types and illustrates how to use them through small examples.

## 1. Fundamental types

### Numeric types

int represents whole numbers; float represents binary floating-point values such as 3.14; complex represents numbers such as 1 + 2j.

```python
a = 10
b = 3.14
c = 1 + 2j

print(type(a))  # Output: <class 'int'>
print(type(b))  # Output: <class 'float'>
print(type(c))  # Output: <class 'complex'>
```

For currency, avoid assuming float represents all decimal fractions exactly. Use Decimal or integer minor units.

### String

str represents immutable Unicode text.

```python
s = "Hello, Python!"
print(type(s))  # Output: <class 'str'>
```

### Boolean

bool represents True and False.

```python
is_true = True
is_false = False

print(type(is_true))  # Output: <class 'bool'>
```

### NoneType

None represents the absence of a value, rather than numeric zero or an empty string.

```python
x = None
print(type(x))  # Output: <class 'NoneType'>
```

## 2. Collection types

### List

list is an ordered, mutable sequence.

```python
my_list = [1, 2, 3, "hello"]
print(type(my_list))  # Output: <class 'list'>
```

### Tuple

tuple is an ordered sequence whose item references cannot be reassigned.

```python
my_tuple = (1, 2, 3, "hello")
print(type(my_tuple))  # Output: <class 'tuple'>
```

A tuple can still refer to a mutable object.

### Dictionary

dict maps hashable keys to values, preserving insertion order in modern Python.

```python
my_dict = {"name": "John", "age": 30}
print(type(my_dict))  # Output: <class 'dict'>
```

### Set

set stores distinct hashable elements without a defined positional order.

```python
my_set = {1, 2, 3, "hello"}
print(type(my_set))  # Output: <class 'set'>
```

Use set() for an empty set; {} creates an empty dictionary.

## 3. Conversion

int(), float(), str(), list(), tuple(), dict(), and set() construct a value of the corresponding type when the given input is valid.

```python
a = "10"
b = int(a)
print(type(b))  # Output: <class 'int'>

c = 3.14
d = str(c)
print(type(d))  # Output: <class 'str'>
```

Conversion is not always lossless: int(3.9) returns 3, set([1,1]) loses duplicates, and int("3.14") raises ValueError. dict() accepts mappings or iterable key-value pairs, not arbitrary lists. Use isinstance for subtype-aware checks and catch expected failures at input boundaries.

## 4. Conclusion and test

Use list for editable sequences, tuple for fixed shapes, dict for keyed records and set for uniqueness. Run type() on each input and assert expected conversions before writing application logic. Use is None to distinguish missing values from valid falsy values.

## Reference

- [Python built-in types](https://docs.python.org/3/library/stdtypes.html)
