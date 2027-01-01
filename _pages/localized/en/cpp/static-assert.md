---
layout: single
lang: en
locale: en-US
title: "C++ static_assert: compile-time checks and template constraints"
excerpt: "Use constant-expression assertions to fail compilation on violated type invariants."
description: "Use constant-expression assertions to fail compilation on violated type invariants."
permalink: /en/cpp/static-assert/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-04-08
last_modified_at: 2027-01-01
---

## What is static_assert?

Introduced in C++11, static_assert checks a constant-expression condition during compilation, emitting a diagnostic if it is false. It is a language declaration, not the runtime assert macro. A true expression is perfectly valid; a permanently false one prevents compilation in a nondependent context. The original explanation incorrectly claimed always-true expressions were not allowed.

The form static_assert(condition, "message"); works since C++11. C++17 additionally permits omitting the message. It is often used in template metaprogramming, ABI assumptions, type traits and configuration validation.

## Working example

```cpp
#include <iostream>
#include <type_traits>

template<class T>
void print(T value) {
    static_assert(std::is_integral<T>::value,
                  "print() requires an integral type.");
    std::cout << value << '\n';
}

int main() {
    static_assert(sizeof(char) == 1, "char has size one byte");
    static_assert(true); // C++17 permits omitted message
    print(10);
    // print("static_assert"); // Uncomment to observe compilation failure
    // static_assert(1 == 0, "error message"); // Always fails
}
```

The ordinary program prints 10. Uncomment print("static_assert") to intentionally instantiate the template with a non-integral type; the compilation should fail with the diagnostic "print() requires an integral type." Uncommenting the always-false assertion also causes failure. This is a compile-fail test, so do not leave those cases enabled in a normal build.

## Runtime versus compile-time assertions

static_assert cannot check user input or data that is only known at runtime. Use validation/error handling for input, and assert for debugging runtime invariants. Since assert may disappear when NDEBUG is defined, never place important side effects inside it. C++20 concepts can express some template constraints directly and improve overload diagnostics.
