---
layout: single
lang: en
locale: en-US
title: "The C++ Standard Template Library: containers, algorithms and iterators"
excerpt: "Select standard containers and compose generic algorithms with iterator ranges."
description: "Select standard containers and compose generic algorithms with iterator ranges."
permalink: /en/cpp/stl/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-26
last_modified_at: 2027-01-01
---

## What is the STL?

The Standard Template Library refers historically to template-based containers, algorithms and iterators now incorporated into the C++ standard library. Templates allow reusable implementations across compatible types. The broader standard library includes other facilities as well.

## 1. Containers

| Kind | Container | Properties |
| --- | --- | --- |
| Sequence | vector | Dynamic contiguous array, random access, amortized fast append |
| Sequence | deque | Fast insertion/removal at both ends, random access |
| Sequence | list | Doubly linked, constant insertion at known iterator, no random access |
| Sequence | forward_list | Singly linked, less link storage than list |
| Sequence | array | Fixed size |
| Ordered associative | set / multiset | Sorted keys, unique / repeated respectively |
| Ordered associative | map / multimap | Key-value pairs, unique / repeated keys |
| Adapter | stack | Last-in, first-out |
| Adapter | queue | First-in, first-out |
| Adapter | priority_queue | Retrieves the highest priority by its comparator, not a fully sorted range |

Unordered associative containers use hashing rather than ordered iteration and generally offer average constant-time lookup. Select based on access pattern, complexity and memory locality; list is not automatically faster than vector for inserts if finding the position or cache misses dominate.

## 2. Algorithms

Most listed algorithms are in algorithm: sort, find, copy, remove, transform and for_each; accumulate is in numeric. remove moves retained elements and returns a new logical end; erase actually removes from a vector. Use the erase-remove idiom or C++20 std::erase. Different algorithms require different iterator categories: sort needs random access, so list uses its own sort member.

## 3. Iterators

begin() points at the first element (or end() for an empty container), end() is one past the last element and must not be dereferenced. ++ advances an appropriate iterator; -- requires a bidirectional or stronger iterator. * accesses an element when dereferenceable. Iterators bridge generic algorithms and concrete storage.

## Complete example

```cpp
#include <iostream>
#include <vector>
#include <algorithm>
#include <iterator>
#include <numeric>

int main() {
    std::vector<int> numbers{5, 2, 8, 1, 9, 4};
    std::sort(numbers.begin(), numbers.end());
    for (int num : numbers) std::cout << num << ' ';
    std::cout << '\n';

    auto it = std::find(numbers.begin(), numbers.end(), 8);
    if (it != numbers.end()) {
        std::cout << "Found 8 at index: " << std::distance(numbers.begin(), it) << '\n';
    }
    std::cout << "Total: " << std::accumulate(numbers.begin(), numbers.end(), 0) << '\n';
    numbers.erase(std::remove(numbers.begin(), numbers.end(), 2), numbers.end());
}
```

Expected sorted sequence is 1 2 4 5 8 9, index of 8 is 4, and total is 29. The erase-remove statement deletes the value 2. Recheck stored iterators after structural modification: vector reallocation invalidates references and iterators, while container-specific rules differ.

## Benefits and caution

Standardized generic code improves reuse, productivity and portability; it also provides documented complexity contracts. It does not guarantee the fastest possible code for every workload. Choose appropriate containers, measure representative operations and inspect iterator lifetime.
