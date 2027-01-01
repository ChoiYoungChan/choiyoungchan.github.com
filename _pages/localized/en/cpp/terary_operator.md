---
layout: single
lang: en
locale: en-US
title: "C++ conditional operator (?:): syntax, value selection and readable examples"
excerpt: "Learn the ternary conditional operator and when an if statement is clearer."
description: "Learn the ternary conditional operator and when an if statement is clearer."
permalink: /en/cpp/terary_operator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-12
last_modified_at: 2027-01-01
---

## The ternary conditional operator

The conditional operator is written as condition ? expression_if_true : expression_if_false. Exactly one of the latter expressions is evaluated, depending on the truth value of the condition. It is the C++ operator that takes three operands. Use it to select a value concisely when a long if/else would obscure a simple decision.

## Basic and practical examples

```cpp
#include <cstdio>

int main() {
    int a = 10, b = 15;
    std::printf("%s\n", a < b ? "b is larger" : "a is at least b");
    int c = (a > b) ? 1 : 0;
    int d = 0;
    std::printf("c = %d, d = %d\n", c, d);

    (a < b) ? (c = 5) : (d = 6);
    std::printf("c = %d, d = %d\n", c, d);

    (a > b) ? (c = 38) : (c = 75, d = 20);
    std::printf("c = %d, d = %d\n", c, d);

    if (a < b) {
        std::printf("conditional branch\n");
        c = a;
        d = 72;
    } else {
        c = 13;
    }
    std::printf("c = %d, d = %d\n", c, d);
}
```

With a=10 and b=15, the first line correctly identifies b as larger. The assignment c = (a > b) ? 1 : 0 gives zero. The conditional assignment to either c or d changes c to 5. The comma-expression branch then changes c to 75 and d to 20. The final equivalent if/else changes c to 10 and d to 72.

The original examples demonstrate multiple assignments using the comma operator, but such side effects make code difficult to scan. For multiple actions, an if statement is normally clearer. Prefer ternary expressions for short value selection, such as const int minimum = a < b ? a : b;. The two value branches must have compatible type and value category according to the language rules. Avoid deeply nested ternaries and remember that the nonselected branch does not execute.
