---
layout: single
lang: en
locale: en-US
title: "C++20 ranges projections: sort records and search with consistent keys"
excerpt: "Learn ranges projections, stable sorting, and the preconditions for lower_bound on structured records."
description: "Learn ranges projections, stable sorting, and the preconditions for lower_bound on structured records."
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /en/cpp/cpp20-ranges-projection-stable-order/
---

A batch queue may be ordered by priority, while a log screen needs alphabetical order. Putting an arbitrary ordering into the record’s comparison operator couples unrelated policies. Treat key extraction and comparison as separate responsibilities.

![Learn ranges projections, stable sorting, and the preconditions for lower_bound on structured records.](/assets/images/coding/2027-01-02-cpp20-ranges-projection-stable-order-en.svg)

## 1. What projection and comparison each do

A projection extracts a key before comparison. With p(x)=x.priority, the algorithm compares comp(p(a), p(b)). Pass a member pointer such as &Task::priority, or a lambda returning a tuple for a multi-key order. The comparator must represent a strict weak ordering. Using <= is invalid because equal elements can be less than themselves.

stable_sort preserves the relative input order of equivalent keys. Ordinary ranges::sort does not make that guarantee. A queue that preserves arrival order among equal priorities needs a stable sort.

## 2. Reproducible C++20 example

Process smaller priorities first and preserve submission order when keys tie. Build with g++ -std=c++20 main.cpp -o demo.

```cpp
#include <algorithm>
#include <cassert>
#include <iostream>
#include <ranges>
#include <string>
#include <vector>

struct Task {
    int priority;
    std::string name;
};

int main() {
    std::vector<Task> jobs{ {3, "export"}, {1, "parse"},
                           {3, "notify"}, {2, "validate"}};

    std::ranges::stable_sort(jobs, std::ranges::less{},
                             &Task::priority);

    auto it = std::ranges::lower_bound(jobs, 3,
                                      std::ranges::less{},
                                      &Task::priority);
    assert(it != jobs.end() && it->priority == 3);
    assert(it->name == "export"); // equal priorities retain order
    for (const auto& job : jobs)
        std::cout << job.name << ' ';
    std::cout << '\n';
}
```

**Expected output**

```text
parse validate export notify
```

## 3. Search preconditions and complexity

lower_bound returns the first position not less than the target. The range must be partitioned for that comparison; sorting under the same comparator and projection is a common way to achieve it. A non-end iterator is not proof of equality: compare the projected key. Sorting by name and searching by priority violates the precondition.

ranges::sort uses O(n log n) comparisons. stable_sort may use O(n log² n) comparisons when extra memory is unavailable, rather than O(n log n) with sufficient memory. On a vector, lower_bound uses O(log n) comparisons and random-access iterator moves; forward-only iterators can still require linear moves.

## 4. Production checks and trade-offs

- Add three records sharing a key and test their relative order.
- Test empty ranges and missing targets without dereferencing end.
- After modifying a priority, restore the sorted invariant before searching.
- Use a deliberate collation policy for locale-sensitive names.

A linear scan is often sufficient for tiny lists. One sort can be amortized over many read-heavy lookups, but repeated mutations may call for an ordered index instead.

## References

- [C++20 / Ranges](https://eel.is/c++draft/alg.sorting)
