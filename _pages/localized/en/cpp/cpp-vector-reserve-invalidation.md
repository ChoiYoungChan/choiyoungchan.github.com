---
layout: single
lang: en
locale: en-US
title: "C++ std::vector reserve versus resize: iterator invalidation and safe removal"
excerpt: "Distinguish size and capacity, understand reallocation, amortized complexity and erase-remove."
description: "Distinguish size and capacity, understand reallocation, amortized complexity and erase-remove."
permalink: /en/cpp/cpp-vector-reserve-invalidation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Why does vector[0] fail after reserve?

std::vector stores a variable-length sequence contiguously. Reserving storage for future elements is distinct from creating elements.

```cpp
#include <cassert>
#include <vector>

int main() {
    std::vector<int> v;
    v.reserve(100);
    assert(v.size() == 0);
    assert(v.capacity() >= 100);

    // v[0] = 42; // No element exists at index 0 yet.
    v.push_back(42);
    assert(v[0] == 42);

    v.resize(10);
    assert(v.size() == 10);
    assert(v[9] == 0);
}
```

reserve(n) requests capacity for at least n elements but does not change size. resize(n) changes the actual element count, destroying removed elements or constructing additional ones as necessary. The commented subscript is invalid because the vector has no element at index 0 yet.

## 1. Iterator invalidation

```cpp
std::vector<int> nums{1, 2, 3};
const auto next = nums.capacity() + 1;
auto it = nums.begin();
nums.reserve(next);
// next exceeds the old capacity; do not use it after reallocation.
it = nums.begin();
assert(*it == 1);
```

When storage is reallocated, existing pointers, references and iterators to the elements are invalidated. Unchanged size does not imply unchanged addresses.

| Operation | Invalidation |
| --- | --- |
| reserve | All iterators if reallocation occurs |
| push_back | All if reallocated; otherwise the previous end iterator |
| erase | Iterators and references at and after the erased position |

## 2. Removing elements while iterating

```cpp
#include <vector>
#include <cassert>

int main() {
    std::vector<int> values{1, 2, 3, 4, 5, 6};
    for (auto it = values.begin(); it != values.end();) {
        if (*it % 2 == 0) {
            it = values.erase(it);
        } else {
            ++it;
        }
    }
    assert((values == std::vector<int>{1, 3, 5}));
}
```

erase returns the iterator to the next element after deletion. Incrementing an already-invalidated iterator is incorrect. Repeatedly erasing individual elements can require O(n²) moves.

In C++20 use std::erase_if(values, [](int n){ return n % 2 == 0; });. Earlier standards use remove_if followed by erase of the trailing range. This removes many matching elements in linear time.

## 3. Complexity and reserve strategy

push_back has amortized O(1) complexity, but an individual reallocation can copy or move O(n) elements. The growth factor is implementation dependent. If the number of additions is reasonably predictable, reserve once before the loop. Repeated reserve(size()+1) can interfere with geometric growth and increase total cost.

## 4. Tests

Run sequences with tens through hundreds of thousands of pushes, logging capacity transitions. Inspect any long-lived iterator or pointer use across reallocations. AddressSanitizer can discover some stale storage reads, but does not detect all iterator misuse. Include empty vectors, middle removal, and erasing the last element in tests.

## References

- [C++ Working Draft: vector capacity](https://eel.is/c++draft/vector.capacity)
- [C++ Working Draft: vector modifiers](https://eel.is/c++draft/vector.modifiers)
