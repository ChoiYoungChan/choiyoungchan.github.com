---
layout: single
lang: en
locale: en-US
title: "C++ macros with #define: substitution, pitfalls and constexpr alternatives"
excerpt: "Learn object-like and function-like macros, and when typed constexpr values or functions are safer."
description: "Learn object-like and function-like macros, and when typed constexpr values or functions are safer."
permalink: /en/cpp/define/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-16
last_modified_at: 2027-01-01
---

## What does #define do?

A macro assigns a name to a preprocessing-token sequence, optionally taking arguments. Named constants can improve readability, but macros have no inherent type or ordinary C++ scope. They are expanded before semantic compilation, not stored as variable objects. A macro constant is not inherently faster than a constexpr value; compilers commonly substitute and optimize both.

## Basic and function-like examples

```cpp
#include <iostream>
#define PI 3.141592
#define SQUARE(x) ((x) * (x))

constexpr double pi = 3.141592;
template<class T> constexpr T square(T x) { return x*x; }

int main() {
    std::cout << PI << ' ' << pi << '\n';
    std::cout << SQUARE(2 + 3) << '\n'; // 25
    int n = 3;
    std::cout << square(n++) << ' ' << n << '\n'; // 9 4
}
```

PI expands to the token 3.141592. SQUARE adds parentheses around the argument and result to handle expressions such as 2+3. Still, SQUARE(n++) evaluates its argument twice and can result in undefined behavior; do not do this. The typed square function evaluates its argument once.

## Bad macro usage

The original article demonstrates defining macros for the start of main, its final brace and an output statement, then writing a program solely with those macros. This works only because tokens are substituted; it hides ordinary C++ syntax from the reader and causes difficult diagnostics. Avoid replacing language constructs with private macros.

## Prefer typed alternatives

Use constexpr variables for constants, inline constexpr functions or templates for computations, and macros primarily for conditional preprocessing or compatibility choices. Use descriptive macro names, avoid side effects in arguments and consider collisions with unrelated headers.
