---
layout: single
lang: en
locale: en-US
title: "C++20 Concepts and requires: express template type contracts clearly"
excerpt: "Express compile-time conditions, choose constrained overloads, and practice requires expressions and static_assert."
description: "Express compile-time conditions, choose constrained overloads, and practice requires expressions and static_assert."
permalink: /en/cpp/cpp20-concepts-requires-contract/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:31:06 +0900
last_modified_at: 2027-01-01 14:32:31 +0900
---

## When template errors occur deep inside an implementation

C++ templates let code be reused across types. But passing a type that does not support the required operations can lead to complicated instantiation diagnostics. C++20 Concepts are a language feature for expressing conditions on types declaratively.

## 1. Use a standard concept

```cpp
#include <concepts>
#include <cassert>

template <std::integral T>
constexpr T twice(T value) {
    return value + value;
}

static_assert(twice(5) == 10);

int main() {
    assert(twice(3L) == 6L);
    // twice(1.5); // does not satisfy integral
}
```

std::integral<T> applies to integer types. Note that bool also satisfies integral. When boolean arithmetic should be excluded, add another constraint. Integer types alone do not eliminate addition overflow.

## 2. Define a concept

```cpp
#include <concepts>
#include <string>
#include <cstddef>

template <class T>
concept HasSize = requires(const T& item) {
    { item.size() } -> std::convertible_to<std::size_t>;
};

template <HasSize T>
std::size_t count_elements(const T& item) {
    return static_cast<std::size_t>(item.size());
}

static_assert(HasSize<std::string>);
static_assert(!HasSize<int>);
```

A requires expression does not call an actual object's method. It checks whether the requested expressions are well-formed and whether return constraints are satisfied. std::convertible_to expresses conversion requirements, but does not automatically validate the meaning of size values or the risk of overflow.

## 3. Select the constrained overload

```cpp
template <typename T>
const char* describe(const T&) {
    return "generic";
}

template <HasSize T>
const char* describe(const T&) {
    return "sized";
}
```

A more constrained overload may be selected for a type satisfying HasSize. When composing user-defined concepts, how the compiler identifies relationships between constraints matters. Textually different but logically equivalent constraints may yield ambiguous overloads under constraint subsumption rules; consider reusing common concepts.

## 4. What should be tested?

- Apply static_assert to supported types and intentionally excluded ones.
- Test behavior for types with valid expressions but incorrect semantics.
- Check const, reference, move-only and other actual caller types.
- Build with a C++20-compatible compiler and standard library.

Concepts express static interface contracts, but do not prove behavioral correctness. Semantic requirements, such as whether a sorting comparator actually satisfies strict weak ordering, need separate testing and design.

## References

- [C++ draft: Template constraints](https://eel.is/c++draft/temp.constr)
- [C++ draft: Requires expressions](https://eel.is/c++draft/expr.prim.req)
