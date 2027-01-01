---
layout: single
lang: en
locale: en-US
title: "C++ type deduction with auto and decltype: references, const and value categories"
excerpt: "Use compile-time examples to distinguish auto, decltype, decltype((expression)), and safe return types."
description: "Use compile-time examples to distinguish auto, decltype, decltype((expression)), and safe return types."
permalink: /en/cpp/auto-decltype/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-03
last_modified_at: 2027-01-01
---

## Overview

C++ type deduction improves readability and generic programming. auto infers a variable type from its initializer according to deduction rules; decltype determines a type from the form and value category of an expression. They are related but not interchangeable.

## 1. auto and references

Plain auto generally strips references and top-level const/volatile, making a value copy. auto& preserves the referenced qualifiers. A pointer's pointee const is not a top-level qualifier, so auto applied to const int* retains const int*. With auto&& and a deduced initializer, reference collapsing makes the result int& for an int lvalue and int&& for an rvalue. A named rvalue reference is itself an lvalue expression when used by name.

Auto simplifies long iterator declarations and C++14 generic lambda parameters. A range-for using auto copies elements; const auto& is preferable when no write is needed and copying is expensive.

## 2. decltype and parentheses

For an unparenthesized id or member-access expression, decltype returns the declared type. Otherwise an lvalue expression gives T&, an xvalue gives T&&, and a prvalue gives T. Consequently decltype(n) and decltype((n)) can differ. With a const object, decltype(pp->x) is the member's declared int, while decltype((pp->x)) is const int&.

## 3. Deduced return values and lifetime

A trailing return type such as decltype(a*b) enables generic arithmetic, including mixed types. When a function returns a const reference, plain auto drops it while decltype preserves it. Never return a reference to a temporary or local by-value parameter; the original examples included a dangling reference. The conditional operator can produce an lvalue when both alternatives are lvalues of the same type; mixing int and double here results in a double prvalue. std::remove_reference_t converts a deduced reference into a value type for copy_min.

## 4. Runnable verification (C++17)

```cpp
#include <iostream>
#include <vector>
#include <utility>
#include <type_traits>

struct Point { int x = 42; };
template<class A, class B>
auto multiply(A a, B b) -> decltype(a*b) { return a*b; }

template<class A, class B>
auto copy_min(A a, B b) -> std::remove_reference_t<decltype(a < b ? a : b)> {
    return a < b ? a : b;
}

const int& stable() { static const int value = 123; return value; }

int main() {
    int n = 40;
    const int c = 42;
    const int& ref = n;
    auto copy = ref;
    auto& alias = ref;
    auto&& l = n;
    auto&& r = 42;
    auto&& moved = std::move(n);
    static_assert(std::is_same_v<decltype(copy), int>);
    static_assert(std::is_same_v<decltype(alias), const int&>);
    static_assert(std::is_same_v<decltype(l), int&>);
    static_assert(std::is_same_v<decltype(r), int&&>);
    static_assert(std::is_same_v<decltype(moved), int&&>);

    volatile int v = 10;
    auto vcopy = v;
    volatile auto vkept = v;
    const int* p = &c;
    auto pcopy = p;
    static_assert(std::is_same_v<decltype(pcopy), const int*>);

    const Point pt{};
    const Point* pp = &pt;
    static_assert(std::is_same_v<decltype(c), const int>);
    static_assert(std::is_same_v<decltype((n)), int&>);
    static_assert(std::is_same_v<decltype(pp->x), int>);
    static_assert(std::is_same_v<decltype((pp->x)), const int&>);

    std::vector<int> vec{10, 20};
    for (auto it = vec.cbegin(); it != vec.cend(); ++it) std::cout << *it << ' ';
    for (const auto& x : vec) std::cout << x << ' ';
    auto first = vec[0];
    decltype(vec[0]) second = vec[0];
    second = 5;
    static_assert(std::is_same_v<decltype(stable()), const int&>);

    double a = 3.14, b = 9.8;
    static_assert(std::is_same_v<decltype(a < b ? a : b), double&>);
    static_assert(std::is_same_v<decltype(n < b ? n : b), double>);
    static_assert(std::is_same_v<decltype(copy_min(a,b)), double>);

    auto sum = [](auto x, auto y) { return x + y; };
    std::cout << '\n' << sum(1.1,5) << ' ' << multiply(2,3) << '\n';
    std::vector<int> empty;
    static_assert(std::is_same_v<decltype(empty[0]), int&>);
}
```

This combines the original examples and corrects spelling mistakes, uninitialized input and dangling reference returns. All static_assert checks should pass. Notice that decltype(empty[0]) is unevaluated: it does not index the empty vector at run time. The copied first element and the reference second element behave differently when changed.

## 5. Comparison

![Original diagram comparing auto and decltype](https://github.com/user-attachments/assets/187ac3a9-25d2-4185-ab7a-67fc4a320339)

| Expression | Deduced type |
| --- | --- |
| auto copy = const_ref | int |
| auto& alias = const_ref | const int& |
| decltype(n) | int |
| decltype((n)) | int& |
| auto p = const_int_ptr | const int* |

Use auto for local values, explicit reference forms for aliasing, and decltype when the exact expression type is part of an API contract. C++14 decltype(auto) also preserves decltype rules, so returning a parenthesized local variable with it may accidentally return a dangling reference.
