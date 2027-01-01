---
layout: single
lang: en
locale: en-US
title: "Python searching: membership, linear search, binary search and hash tables"
excerpt: "Choose searching methods according to data ordering, size, duplicate handling and repeated lookup cost."
description: "Choose searching methods according to data ordering, size, duplicate handling and repeated lookup cost."
permalink: /en/python/searching/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## The cost of finding data

Search locates a value or values satisfying a condition. Input size and whether data is already sorted determine the right method.

## 1. Built-in tools

### in checks membership

```python
numbers = [1, 2, 3, 4, 5]
print(3 in numbers)  # Output: True
print(6 in numbers)  # Output: False

text = "Hello, World!"
print("World" in text)  # Output: True
```

### index finds the first position

```python
numbers = [1, 2, 3, 4, 5]
print(numbers.index(3))  # Output: 2

# numbers.index(6)  # raises ValueError
```

index raises ValueError when absent; call it only when presence is guaranteed or catch the exception.

### str.find searches a substring

```python
text = "Hello, World!"
print(text.find("World"))  # Output: 7
print(text.find("Python"))  # Output: -1
```

It returns -1 when missing. Do not treat -1 as a valid index.

## 2. Linear search

```python
def sequential_search(arr, target):
    for i in range(len(arr)):
        if arr[i] == target:
            return i
    return -1
```

Time O(n), space O(1); no ordering requirement. Return -1 for absence and test an empty collection.

## 3. Binary search

```python
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1
```

For an ascending sorted list, every iteration halves the remaining interval, so time is O(log n). It may return any matching position when duplicates exist. Use bisect_left to locate the first matching position, then check that it is within bounds and equals the target.

## 4. Hash tables

```python
my_dict = {"apple": 1, "banana": 2, "cherry": 3}
print("apple" in my_dict)  # Output: True
print(my_dict.get("banana"))  # Output: 2
```

dict and set provide average O(1) membership for ordinary hashable keys, but require memory and construction cost. For one lookup on a short list, building a set may cost more than a scan.

## 5. Custom search

```python
def find_even_numbers(arr):
    even_numbers = []
    for num in arr:
        if num % 2 == 0:
            even_numbers.append(num)
    return even_numbers

numbers = [1, 2, 3, 4, 5, 6]
even_numbers = find_even_numbers(numbers)
print(even_numbers)  # Output: [2, 4, 6]
```

This returns every matching value, unlike search functions returning one index.

## 6. Verification

Test present, absent, first and last values, duplicate data and empty lists. Binary search requires sorted data and efficient random access. Compare total cost including sorting or building an index, not just the cost of one query.

## Reference

- [Python bisect](https://docs.python.org/3/library/bisect.html)
