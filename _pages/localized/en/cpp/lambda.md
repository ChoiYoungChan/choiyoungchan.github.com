---
layout: single
lang: en
locale: en-US
title: "C++ lambda expressions: captures, arguments and return values"
excerpt: "Understand lambda syntax and value/reference captures, including lifetime and inline considerations."
description: "Understand lambda syntax and value/reference captures, including lifetime and inline considerations."
permalink: /en/cpp/lambda/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-12
last_modified_at: 2027-01-01
---

## What is a lambda?

A lambda expression creates an unnamed callable object. Its basic form is [capture](parameters) { body }, optionally followed by arguments to invoke it immediately. A return value may be deduced; a trailing return type can specify one explicitly. A parameterless lambda can omit the parentheses when allowed by the language version and surrounding syntax.

## Capture modes

A lambda can capture automatic local variables visible in the enclosing scope; it does not copy every variable merely because the default capture exists.

| Syntax | Meaning |
| --- | --- |
| [] | No captures |
| [=] | Copy odr-used variables by default |
| [&] | Reference odr-used variables by default |
| [&x] | Only x by reference |
| [x] | Only x by value |
| [=, &x] | Default by value except x by reference |
| [&, x] | Default by reference except x by value |
| [this] | Capture the current object's pointer; not the object itself |

In member functions, implicit this capture with [=] is deprecated in C++20. Explicit capture is clearer; C++17 [*this] captures a copy of the object if that is what is required. Values copied into the closure are normally observed as const unless mutable is specified.

## Complete examples

```cpp
#include <algorithm>
#include <iostream>

void sum(int a, int b) { std::cout << a + b << '\n'; }

int main() {
    int a = 10, b = 20;
    sum(a, b);
    [](int x, int y) { std::cout << x + y << '\n'; }(a, b);

    auto max_count = [=]() { return a > b ? a : b; };
    auto no_arg = [] { return 200; };
    auto product = [](int x, int y) { return x * y; };
    auto update = [&a, b] { a += b; };

    std::cout << max_count() << ' ' << no_arg() << ' ' << product(2, 3) << '\n';
    update();
    std::cout << a << '\n';
}
```

The ordinary function and immediately invoked lambda both output 30. The capture-by-value max_count returns 20, correcting the original self-comparison typo. The no-argument expression returns 200 and the product returns 6. The reference capture updates a to 30; captured copies in existing closures remain unchanged.

## Benefits and limitations

A lambda avoids writing a separate class for a small callable and may be inlined by the optimizer; inlining is not guaranteed and is not exclusive to lambdas. Debugging heavily optimized code can be harder. Reference captures can dangle when a lambda escapes its defining scope, especially in asynchronous tasks; ensure lifetime or copy the required values. Prefer narrowly scoped, explicit captures.
