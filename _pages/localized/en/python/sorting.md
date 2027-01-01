---
layout: single
lang: en
locale: en-US
title: "Python sorting: built-in tools and five classic sorting algorithms"
excerpt: "Compare sorted and list.sort, implement five classic algorithms, and choose keys, complexity and stability."
description: "Compare sorted and list.sort, implement five classic algorithms, and choose keys, complexity and stability."
permalink: /en/python/sorting/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Sorting data

Sorting arranges values by a criterion, such as ascending numbers, descending scores or lexicographic strings. It supports analysis, searching and presentation.

## 1. Built-in sorting

sorted() accepts an iterable and returns a new list.

```python
numbers = [3, 1, 4, 1, 5, 9, 2]
sorted_numbers = sorted(numbers)
print(sorted_numbers)  # Output: [1, 1, 2, 3, 4, 5, 9]
```

list.sort() mutates the list and returns None.

```python
numbers = [3, 1, 4, 1, 5, 9, 2]
numbers.sort()
print(numbers)  # Output: [1, 1, 2, 3, 4, 5, 9]
```

reverse selects descending order; key extracts the comparison criterion.

```python
numbers = [3, 1, 4, 1, 5, 9, 2]
sorted_numbers = sorted(numbers, reverse=True)
print(sorted_numbers)  # Output: [9, 5, 4, 3, 2, 1, 1]

words = ["apple", "banana", "cherry", "date"]
sorted_words = sorted(words, key=len)
print(sorted_words)  # Output: ['date', 'apple', 'banana', 'cherry']
```

Both Python sorting methods are stable: records with equal keys retain relative order.

## 2. Classical algorithms

### Bubble sort

Compare and exchange adjacent values. This simple version takes O(n²) time even for sorted data; it retains stability by swapping only strictly greater elements.

```python
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
```

### Selection sort

Select the minimum of the unsorted region and move it forward. O(n²) comparisons, O(n) swaps; not generally stable. Fewer swaps do not guarantee lower runtime.

```python
def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
```

### Insertion sort

Insert each element into its sorted prefix. Best O(n) on already sorted data; worst O(n²). Useful for small or nearly sorted inputs.

```python
def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[i] = key
```

### Merge sort

Split recursively, then merge. O(n log n) time and O(n) extra working memory for this list implementation. Use <= when merging from the left to preserve stability on equal keys.

```python
def merge_sort(arr):
    if len(arr) > 1:
        mid = len(arr) // 2
        left_half = arr[:mid]
        right_half = arr[mid:]

        merge_sort(left_half)
        merge_sort(right_half)

        i = j = k = 0
        while i < len(left_half) and j < len(right_half):
            if left_half[i] <= right_half[j]:
                arr[k] = left_half[i]
                i += 1
            else:
                arr[k] = right_half[j]
                j += 1
            k += 1

        while i < len(left_half):
            arr[k] = left_half[i]
            i += 1
            k += 1

        while j < len(right_half):
            arr[k] = right_half[j]
            j += 1
            k += 1
```

### Quick sort

Partition around a pivot and recur. This version builds new lists and handles equal numbers together. Average O(n log n), worst O(n²); recursion may exceed limits.

```python
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)
```

## 3. Custom sorting

```python
students = [("Alice", 80), ("Bob", 90), ("Charlie", 70)]
sorted_students = sorted(students, key=lambda student: student[1], reverse=True)
print(sorted_students)  # Output: [('Bob', 90), ('Alice', 80), ('Charlie', 70)]
```

## 4. Verification and selection

For ordinary Python applications prefer built-in sorting; CPython uses an adaptive stable algorithm and handles runs of already sorted elements. Compare hand-written algorithms using identical inputs, copy lists before in-place methods, and assert against sorted(). Test duplicates, empty input, reversed input and equal-key records.

## Reference

- [Python Sorting HOWTO](https://docs.python.org/3/howto/sorting.html)
