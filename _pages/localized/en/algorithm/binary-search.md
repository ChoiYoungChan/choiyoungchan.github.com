---
layout: single
lang: en
locale: en-US
title: "Binary search in C++: search, lower_bound and upper_bound"
excerpt: "Binary search on sorted random-access data; compare standard library bounds and handle the end iterator safely."
description: "Binary search on sorted random-access data; compare standard library bounds and handle the end iterator safely."
permalink: /en/algorithm/binary-search/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-04-05
last_modified_at: 2027-01-01 22:40:00 +0900
---

## How binary search works

Binary search finds a value in sorted data by ruling out half of the remaining range on each step. Compare the middle item with the target. For ascending order, discard the left half when the middle value is smaller and discard the right half when it is larger. If the middle matches, the search succeeds; an empty range means the value is absent. A safe midpoint calculation is `lo + (hi-lo)/2`.

Searching a sorted vector takes O(log n) comparisons, rather than a linear scan's O(n). Doubling the vector length adds roughly one comparison. The main limitation is that the data must already satisfy the comparison order; sorting a collection just for one search can be more expensive than scanning it. Non-random-access iterators can also incur linear iterator movement.

## Bound operations

| Operation | Meaning |
| --- | --- |
| binary_search | Whether an equal item exists |
| lower_bound | First item not less than the target |
| upper_bound | First item greater than the target |

For duplicates, the half-open range [lower_bound, upper_bound) contains all equal items. Both bound functions can return end, so never dereference without checking.

## C++ example

```cpp
#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> a{2,5,8,12,16,23,38,56,72,91};
    std::cout << std::boolalpha
              << std::binary_search(a.begin(), a.end(), 23) << '\n'
              << std::binary_search(a.begin(), a.end(), 42) << '\n';
    for (int target : {15,16,100}) {
        auto l = std::lower_bound(a.begin(), a.end(), target);
        auto u = std::upper_bound(a.begin(), a.end(), target);
        std::cout << target << ": lower=" << l-a.begin()
                  << ", upper=" << u-a.begin() << '\n';
        if (l != a.end() && *l == target)
            std::cout << "found at " << l-a.begin() << '\n';
    }
}
```

Expected: true for 23, false for 42; lower/upper indices for 15 are 4/4, for 16 are 4/5, and for 100 they are 10/10. This extends the original example to include an out-of-range lookup without dereferencing end.

For a descending sequence, use the corresponding comparator consistently. Test empty data and repeated keys as well as the smallest and largest items.
