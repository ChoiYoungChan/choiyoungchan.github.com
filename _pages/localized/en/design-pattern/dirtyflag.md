---
layout: single
lang: en
locale: en-US
title: "Dirty Flag pattern in C++: defer expensive recomputation until needed"
excerpt: "Cache derived data and invalidate it when upstream values change, with a transform example."
description: "Cache derived data and invalidate it when upstream values change, with a transform example."
permalink: /en/design-pattern/dirtyflag/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-15
last_modified_at: 2027-01-01
---

## What is the Dirty Flag pattern?

The Dirty Flag pattern is an optimization technique that records whether primary data has changed since a derived result was computed. Like a laundry basket marked "needs washing," a dirty flag indicates that a calculation is required; a clean flag allows reuse of existing data. Multiple updates can be coalesced into one expensive recomputation.

## Elements and lifecycle

- Primary data: inputs to the calculation.
- Dirty flag: Boolean indicating whether the cached result is stale.
- Calculation and cache: derived result and the operation that produces it.

On initialization the cache must be considered dirty unless it already holds a valid result. Each mutation invalidates the cache. A reader checks the flag, rebuilds if necessary, then clears the flag only when computation succeeds; otherwise it reuses the previous result.

## Example: cached translation matrix

```cpp
#include <array>
#include <cassert>
#include <iostream>

class Transform {
    float x_, y_, z_;
    bool dirty_ = true;
    using Matrix = std::array<float, 16>;
    Matrix matrix_{};
    int computations_ = 0;

public:
    Transform(float x, float y, float z) : x_(x), y_(y), z_(z) {}

    void SetPosition(float x, float y, float z) {
        if (x_ == x && y_ == y && z_ == z) return;
        x_ = x; y_ = y; z_ = z;
        dirty_ = true;
    }

    Matrix GetMatrix() {
        if (dirty_) {
            std::cout << "Calculating matrix...\n";
            matrix_ = {1,0,0,x_, 0,1,0,y_, 0,0,1,z_, 0,0,0,1};
            ++computations_;
            dirty_ = false;
        }
        return matrix_;
    }

    int Computations() const { return computations_; }
};

int main() {
    Transform transform(1,2,3);
    auto first = transform.GetMatrix();
    auto second = transform.GetMatrix();
    assert(first == second && transform.Computations() == 1);

    transform.SetPosition(4,5,6);
    auto third = transform.GetMatrix();
    assert(third[3] == 4 && third[7] == 5 && third[11] == 6);
    assert(transform.Computations() == 2);
}
```

The result is a simplified row-major 4×4 translation matrix; rotation and scale are omitted. Translation occupies indices 3, 7 and 11 with this convention. The program prints "Calculating matrix..." exactly twice: the first access and the first access after SetPosition changes data. Reading a second time and assigning the same coordinates does not trigger recomputation. Returning the array by value avoids exposing mutable internal storage or a stale borrowed pointer.

## Advantages and tradeoffs

Dirty flags reduce repeated CPU work, provide caching behavior and are often simple to implement. The overhead is a flag check, additional stored data and invalidation logic; for cheap calculations this may not pay off. Every mutation path must invalidate all affected caches. In a transform hierarchy, changing a parent may invalidate descendants.

Concurrency requires synchronization of the inputs, dirty flag and cached result together. An atomic flag alone does not protect the matrix from a data race, or prevent a writer from being lost while another thread clears the flag. Use a lock or a versioned publication protocol with well-defined ownership if sharing across threads.

## Where to apply it

- Graphics transformations: recompute a matrix only after position, scale or rotation changes.
- Game engines: rebuild dirty bounds or derived physics properties; physics simulation itself may need continuous timesteps.
- UI: redraw components when content or layout changes.
- Data sync: mark changed records for transmission while separately handling acknowledgement and retries.

Test repeated reads, multiple writes before reading, unchanged input, initialization and failure of recomputation. Measure the number and cost of actual recomputations, not only elapsed time.
