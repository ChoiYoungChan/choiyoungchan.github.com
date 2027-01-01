---
layout: single
lang: en
locale: en-US
title: "C++ perfect forwarding with std::forward: forwarding references and overloads"
excerpt: "Preserve value categories when passing deduced arguments to another function or constructor."
description: "Preserve value categories when passing deduced arguments to another function or constructor."
permalink: /en/cpp/forward/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-04
last_modified_at: 2027-01-01
---

## Why perfect forwarding?

Generic wrappers and factories should preserve an argument's value category so that a target can choose the same overload as if the wrapper had not intervened. Otherwise a temporary can become an lvalue expression after acquiring a parameter name, causing surprising overload selection or copies.

## Forwarding references and reference collapsing

A function parameter T&& is a forwarding reference when T is a deduced, cv-unqualified template type parameter in that context. Passing an int lvalue deduces T=int&, and reference collapsing produces int&. Passing an int rvalue deduces T=int, producing int&&. A named arg is an lvalue expression even when its declared type is int&&.

std::forward<T>(arg) casts according to the deduced T, preserving lvalue versus rvalue semantics. This is based on type deduction, reference collapsing and the library overload contract; runtime value-category detection is not involved. std::move instead unconditionally casts to an rvalue (subject to qualifiers).

## Complete example

```cpp
#include <iostream>
#include <utility>
#include <memory>
#include <string>

void Foo(int& arg) { std::cout << "Foo(int&) called: " << arg << '\n'; }
void Foo(int&& arg) { std::cout << "Foo(int&&) called: " << arg << '\n'; }

template<class T>
void Wrapper(T&& arg) {
    Foo(std::forward<T>(arg));
}

template<class T, class... Args>
std::unique_ptr<T> make_owned(Args&&... args) {
    return std::make_unique<T>(std::forward<Args>(args)...);
}

int main() {
    int x = 10;
    Wrapper(x);
    Wrapper(20);
    auto text = make_owned<std::string>(3, 'a');
    std::cout << *text << '\n';
}
```

Foo definitions must be visible before the Wrapper template in this int example; that corrects the original unqualified lookup problem. The first Wrapper prints Foo(int&) called: 10 and the second Foo(int&&) called: 20. The factory prints aaa. make_unique requires C++14.

## Applications and cautions

Use forwarding in callable wrappers, factories and emplace-like APIs to avoid unnecessary copies and preserve intended overloads. A move constructor's non-deduced rvalue parameter is not a forwarding reference; typically it uses std::move for members, while a generic forwarding constructor uses std::forward.

Not every T&& is a forwarding reference (const T&& and class-template T&& with a fixed T are examples). Explicitly forward only the parameter being forwarded, avoid forwarding the same potentially consumed object multiple times, and ensure returned or stored references outlive their use. As a rule, forward at the last intended transfer rather than introducing accidental moves.
