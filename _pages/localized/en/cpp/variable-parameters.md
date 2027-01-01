---
layout: single
lang: en
locale: en-US
title: "Variable arguments in C++: va_list and variadic templates"
excerpt: "Implement variable-length argument lists and understand the type-safety tradeoff."
description: "Implement variable-length argument lists and understand the type-safety tradeoff."
permalink: /en/cpp/variable-parameters/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-11-21
last_modified_at: 2027-01-01
---

## Variable-length parameter lists

Sometimes the number of arguments differs from call to call. The C-style variadic mechanism is available through the cstdarg header (the C equivalent is stdarg.h). It is useful for legacy APIs, but modern C++ typically favors variadic templates.

A signature such as void AddWidget(int count, ...) has a fixed last named argument followed by the ellipsis. std::va_list is an implementation-defined type rather than necessarily a pointer. va_start initializes traversal using that named argument, va_arg reads the next argument of the specified promoted type and advances the state, and va_end finishes traversal.

## Example and correct counts

```cpp
#include <cstdio>
#include <cstdarg>

void AddWidget(int count, ...) {
    std::va_list args;
    va_start(args, count);
    for (int i = 0; i < count; ++i) {
        std::printf("%d ", va_arg(args, int));
    }
    va_end(args);
    std::printf("\n");
}

template<class... Ts>
void print_widgets(Ts... values) {
    ((std::printf("%d ", values)), ...); // C++17, use int arguments
    std::printf("\n");
}

int main() {
    AddWidget(1, 10);
    AddWidget(2, 10, 20);
    AddWidget(3, 10, 20, 30);
    print_widgets(10, 20, 30);
}
```

Expected output is one row with 10, then 10 20, then 10 20 30, followed by the template row. The original call examples supplied counts that were one too low; count must correspond to the actual number consumed. va_arg cannot infer the number or type of the remaining arguments, so mismatched counts and types can cause undefined behavior. Default argument promotions matter: float is passed as double, and many narrow integer types as int.

## Modern alternative

A variadic template expands a parameter pack at compile time. The example's fold expression requires C++17 and assumes int values because of printf's format; a generic version can use stream insertion or an explicit type constraint. When all arguments have one type, a container or initializer_list can be simpler. Prefer typed interfaces, especially when a mismatch would corrupt a call.
