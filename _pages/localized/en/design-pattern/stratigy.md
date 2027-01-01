---
layout: single
lang: en
locale: en-US
title: "Strategy Pattern in C++: swap algorithms at runtime"
excerpt: "Learn Strategy interfaces, Context delegation, sorting example and runtime ownership."
description: "Learn Strategy interfaces, Context delegation, sorting example and runtime ownership."
permalink: /en/design-pattern/stratigy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-15
last_modified_at: 2027-01-01 23:08:00 +0900
---

## Strategy concept

Strategy is a behavioral pattern that encapsulates several algorithms performing the same task behind one contract. The caller chooses a suitable implementation at runtime, much like choosing a mode of travel depending on distance and circumstances.

## Participants and operation

Context holds a strategy and delegates the operation. Strategy defines the algorithm interface. Concrete strategies implement the behavior. A client constructs the Context, selects a strategy, invokes the Context, and may replace the strategy as circumstances change.

## Benefits and costs

Separating algorithms makes them easier to test, replace and extend without modifying Context's stable operation. It supports open/closed design where the contract remains stable. Clients or a selection policy must know which strategy to choose, and many small strategies can introduce overhead and management complexity.

## C++ sorting example

```cpp
#include <iostream>
#include <vector>
#include <algorithm>
#include <memory>
#include <utility>

// Strategy interface
class SortStrategy {
public:
    virtual void Sort(std::vector<int>& data) = 0;
    virtual ~SortStrategy() {}
};

// Concrete strategy: bubble sort
class BubbleSort : public SortStrategy {
public:
    void Sort(std::vector<int>& data) override {
        std::cout << "Using Bubble Sort" << std::endl;
        // Simplified bubble sort
        for (std::size_t i = 0; i + 1 < data.size(); ++i) {
            for (std::size_t j = 0; j + 1 < data.size() - i; ++j) {
                if (data[j] > data[j + 1]) {
                    std::swap(data[j], data[j + 1]);
                }
            }
        }
    }
};

// Concrete strategy: std::sort
class StdSort : public SortStrategy {
public:
    void Sort(std::vector<int>& data) override {
        std::cout << "Using std::sort" << std::endl;
        std::sort(data.begin(), data.end());
    }
};

// Context
class Sorter {
private:
    std::unique_ptr<SortStrategy> strategy_;
public:
    explicit Sorter(std::unique_ptr<SortStrategy> strategy) : strategy_(std::move(strategy)) {}

    void SetStrategy(std::unique_ptr<SortStrategy> strategy) {
        strategy_ = std::move(strategy);
    }

    void SortData(std::vector<int>& data) {
        strategy_->Sort(data);
    }

};

int main() {
    std::vector<int> data = {5, 2, 8, 1, 9, 4};

    // Use bubble sort
    Sorter sorter(std::make_unique<BubbleSort>());
    sorter.SortData(data);

    for (int val : data) std::cout << val << " ";
    std::cout << std::endl;

    data = {5, 2, 8, 1, 9, 4}; // Reset data

    // Use std::sort
    sorter.SetStrategy(std::make_unique<StdSort>());
    sorter.SortData(data);

    for (int val : data) std::cout << val << " ";
    std::cout << std::endl;

    return 0;
}
```

The revised example uses unique_ptr, avoiding accidental shallow pointer copies and manual release when replacing strategies. BubbleSort uses safe unsigned-loop bounds, including empty input; std::sort is preferable for ordinary sorting. The Context assumes a non-null strategy. If callers may supply null, validate it in the constructor and setter.

## Verification

Compile with C++14+ and compare results: both strategies should produce 1 2 4 5 8 9. Test empty input, single values, duplicates and reverse order. Measure bubble sort's O(n²) behavior against std::sort, and verify selecting an algorithm does not change the output contract. In simple cases a function or callable object can be a lighter-weight strategy than a class hierarchy.
