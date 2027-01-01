---
layout: single
lang: en
locale: en-US
title: "C++ bits/stdc++.h: convenience, portability and safer alternatives"
excerpt: "Understand GCC's aggregate header and use explicit dependencies for portable projects."
description: "Understand GCC's aggregate header and use explicit dependencies for portable projects."
permalink: /en/cpp/bits-stdc/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-03
last_modified_at: 2027-01-01
---

## What is bits/stdc++.h?

The header is a libstdc++ implementation convenience header that includes many C and C++ standard-library headers together. It may be available when compiling with GCC or certain Clang/libstdc++ configurations, making short programming-contest solutions quick to write. It is not a standard C++ header and is not guaranteed by the language or another standard library.

The original example showed the following historical header list. Actual contents vary by implementation version and language mode:

````#include <bits/stdc++.h>````

The C library headers include assertions, character functions, mathematics, strings, time and numeric limits. The C++ collection includes I/O, sequences, maps, sets, algorithms, iterators, exceptions, memory and strings, with C++11-conditioned facilities such as atomic, thread, future and unordered containers. Some compatibility headers change availability in newer language modes.

## How should I use it?

On a GCC/libstdc++ setup that already provides the header, `#include <bits/stdc++.h>` can be used directly for a throwaway exercise. On MSVC or libc++, do not download an arbitrary copy and add it to Visual Studio's toolchain include directory as the original installation instructions suggested. That can introduce unsupported dependencies, version-specific errors and changes to a global installation.

Use standard headers explicitly:

```cpp
#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> values{3, 1, 2};
    std::sort(values.begin(), values.end());
    for (int x : values) std::cout << x << ' ';
}
```

Expected output: 1 2 3. This version needs no nonstandard aggregate header and can compile on conforming C++11-or-newer toolchains.

## Build time and maintainability

Including unrelated headers may increase parsing and dependency costs. Production code benefits from explicit direct includes, stable dependencies and portability. If shared compile overhead is genuinely important, use the compiler/build system's supported precompiled-header facility rather than manually modifying global compiler directories. Contest code confined to a known judge environment is a different tradeoff.
