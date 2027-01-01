---
layout: single
lang: en
locale: en-US
title: "C++ move semantics and noexcept: why std::move does not guarantee a move"
excerpt: "Understand lvalues, rvalues, noexcept move constructors and move_if_noexcept with C++17 experiments."
description: "Understand lvalues, rvalues, noexcept move constructors and move_if_noexcept with C++17 experiments."
permalink: /en/cpp/cpp-move-noexcept-vector/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Does std::move move memory?

std::move(x) is a cast that lets an appropriate constructor or assignment operator treat x as an rvalue. It does not perform a copy or transfer storage itself. The selected overload determines what happens.

```cpp
#include <string>
#include <utility>

std::string a = "hello";
std::string b = std::move(a);
// b contains "hello"; a is valid but has an unspecified value.
a = "reused";
```

Here b contains "hello", while the moved-from standard-library string remains valid but its value is unspecified. Assigning "reused" is valid; assuming a is empty is not portable.

## 1. noexcept and vector reallocation

When vector reallocates, existing elements must be constructed in the new storage. If moving might throw and copying is available, the implementation may choose copies to preserve a strong exception guarantee.

```cpp
#include <iostream>
#include <utility>
#include <vector>

struct Item {
    std::vector<int> data;
    explicit Item(int n) : data(n) {}

    Item(const Item& other) : data(other.data) {
        std::cout << "copy\n";
    }
    Item(Item&& other) noexcept : data(std::move(other.data)) {
        std::cout << "move\n";
    }
};

int main() {
    std::vector<Item> items;
    items.emplace_back(1000);
    items.reserve(items.capacity() + 1);
}
```

Because the requested capacity exceeds the current capacity, reserve reallocates. Observe whether the copy or move constructor prints a message. Remove noexcept and try again with the same standard library. Differences in implementations do not imply a violation of the container contract.

## 2. The move_if_noexcept contract

Using the Item type above:

```cpp
#include <type_traits>
#include <utility>

static_assert(std::is_nothrow_move_constructible_v<Item>);
static_assert(std::is_same_v<
    decltype(std::move_if_noexcept(std::declval<Item&>())), Item&&>);
```

move_if_noexcept returns an rvalue reference when moving is nonthrowing or copying is unavailable. Otherwise it returns a const lvalue reference, enabling a copy. Declaring a throwing function noexcept just to speed up a container is incorrect: if an exception escapes, std::terminate is called.

## 3. The const trap and return values

```cpp
const std::string source = "payload";
std::string result = std::move(source);
```

The resulting expression is const std::string&&, so the usual move constructor cannot bind to it and copying is selected. In a factory returning a named local, prefer return local; because return std::move(local); may prevent named return-value optimization (NRVO).

## 4. Measurement and design

Count allocation events as well as copies/moves. Keep the compiler optimization level, data size and standard library constant. Test the behavior when constructing an element throws. Prefer the Rule of Zero: let standard containers and resource handles manage ownership instead of implementing five special member functions when not needed.

## References

- [C++ Working Draft: move, forward, move_if_noexcept](https://eel.is/c++draft/forward)
- [C++ Working Draft: vector capacity](https://eel.is/c++draft/vector.capacity)
