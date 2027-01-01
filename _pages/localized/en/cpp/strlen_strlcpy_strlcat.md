---
layout: single
lang: en
locale: en-US
title: "Implement C-style string functions in C++: strlen, strlcpy, strlcat and strcmp"
excerpt: "Learn null-terminated strings, bounded copying and concatenation, and lexical comparison."
description: "Learn null-terminated strings, bounded copying and concatenation, and lexical comparison."
permalink: /en/cpp/strlen_strlcpy_strlcat/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-11
last_modified_at: 2027-01-01
---

## C-style strings and their bounds

A C-style string is a sequence of bytes followed by a null terminator. The original tutorial implements length, copy, concatenation and comparison manually. A correct implementation also needs an explicit destination capacity, valid null-terminated source, and nonoverlapping input/output buffers where required.

## 1. strlen: measure the bytes before the terminator

Scan forward until the first zero byte, counting the number of bytes. This is O(n), excludes the terminator, and measures bytes rather than Unicode characters. An unterminated buffer is not a valid input.

## 2. Copy: strcpy versus strlcpy

The original strcpy loop copies all source characters and appends a null byte; blindly doing this overruns a smaller destination. A strlcpy-style function copies at most capacity−1 bytes, terminates when capacity is positive, and returns the full source length. A return value greater than or equal to capacity signals truncation.

## 3. Concatenate: strcat versus strlcat

strcat locates the destination terminator and appends another string, but cannot know the remaining capacity. A strlcat-style function checks only within the specified capacity, then copies into the remaining space. It returns the total length attempted, so a caller can detect truncation. Do not use overlapping buffers.

## 4. Compare: strcmp

The original equality test returned strings "true" and "false". Standard strcmp is a lexical comparison: negative, zero, or positive. Compare the first unequal unsigned byte, treating a shorter matching prefix as smaller. Do not compare the numeric result to exactly −1 or +1.

## Complete corrected examples

```cpp
#include <cassert>
#include <cstddef>
#include <cstring>
#include <string_view>

std::size_t my_strlen(const char* s) {
    std::size_t n = 0;
    while (s[n] != '\0') ++n;
    return n;
}

std::size_t my_strlcpy(char* dest, const char* src, std::size_t cap) {
    const auto len = my_strlen(src);
    if (cap > 0) {
        std::size_t i = 0;
        while (i < len && i < cap - 1) { dest[i] = src[i]; ++i; }
        dest[i] = '\0';
    }
    return len;
}

std::size_t my_strlcat(char* dest, const char* src, std::size_t cap) {
    std::size_t d = 0;
    while (d < cap && dest[d] != '\0') ++d;
    const auto s = my_strlen(src);
    if (d == cap) return cap + s;
    my_strlcpy(dest + d, src, cap - d);
    return d + s;
}

int my_strcmp(const char* a, const char* b) {
    while (*a && *b && *a == *b) { ++a; ++b; }
    return static_cast<unsigned char>(*a) - static_cast<unsigned char>(*b);
}

int main() {
    char buf[8]{};
    assert(my_strlen("star") == 4);
    assert(my_strlcpy(buf, "star", sizeof buf) == 4);
    assert(my_strlcat(buf, "fish", sizeof buf) == 8);
    assert(std::string_view(buf) == "starfis");
    assert(my_strcmp("star", "star") == 0);
    assert(my_strcmp("star", "start") < 0);
}
```

The test copies "star" into eight bytes, attempts to append "fish", and detects truncation: the attempted length is 8, while the stored string is "starfis" plus the terminator. Compare equal strings, a shorter prefix, empty strings, and capacity 0. Source pointers must point to valid terminated strings. The code runs with C++17; std::string is usually preferred for general application strings.

The bounded strlcpy/strlcat names are not universally available in the C++ standard library, so the examples use their own function names and document their return contracts.
