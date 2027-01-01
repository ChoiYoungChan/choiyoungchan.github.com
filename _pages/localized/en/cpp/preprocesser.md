---
layout: single
lang: en
locale: en-US
title: "The C++ preprocessor: includes, macros and conditional compilation"
excerpt: "Learn preprocessing directives and use compile-time feature switches."
description: "Learn preprocessing directives and use compile-time feature switches."
permalink: /en/cpp/preprocesser/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-01
last_modified_at: 2027-01-01
---

## What is preprocessing?

Before C++ semantic compilation, preprocessing processes directives, expands macros and includes headers. It is conceptually a translation phase, not necessarily a separate executable. Directives ordinarily start with # and end at the logical newline. Examples include #include, #define, #if, #ifdef and #endif. Region-folding directives are compiler/editor extensions rather than standard C++.

## Include headers

Angle brackets usually select configured header search locations, while quotes typically start with the local or configured project search. Exact behavior is implementation-defined.

| Header | Main use |
| --- | --- |
| iostream | Input and output streams |
| string | std::string |
| chrono | Time and durations |
| filesystem | Filesystem operations (C++17) |
| thread | Threads |
| iomanip | I/O formatting |
| fstream | File streams |
| vector | std::vector |

## Macro and conditional example

```cpp
#include <iostream>
#include <vector>
// #include "MemoryBlock.h" // Enable if the local header exists

#define FEATURE_DIAGNOSTICS 1

int main() {
#if FEATURE_DIAGNOSTICS
    std::cout << "Diagnostics enabled\n";
#endif
    std::vector<int> values{1, 2, 3};
    std::cout << values.size() << '\n';
}
```

The macro is expanded in the #if condition; defining FEATURE_DIAGNOSTICS as 0 excludes that block. #ifdef checks whether a macro is defined regardless of its value. For a macro explicitly set to 0 or 1, #if is more suitable. The expected output with 1 is "Diagnostics enabled" and 3.

See [macros in C++](/cpp/define/) for additional examples. Prefer constexpr values and typed functions when the operation need not influence preprocessing. Use include guards in headers to prevent repeated definitions, and keep feature switches centralized.
