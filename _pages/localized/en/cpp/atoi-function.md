---
layout: single
lang: en
locale: en-US
title: "Implementing atoi in C++: whitespace, signs and overflow"
excerpt: "Learn how decimal text becomes an integer and implement a bounded conversion with clear errors."
description: "Learn how decimal text becomes an integer and implement a bounded conversion with clear errors."
permalink: /en/cpp/atoi-function/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-08
last_modified_at: 2027-01-01
---

## What does atoi do?

The classic atoi function converts a string to a decimal integer. Leading ASCII spaces (codes 9–13 and 32) are ignored, at most one optional plus/minus sign is accepted, and consecutive digits are read until the first other character. For ASCII, subtracting '0' (48) yields the numeric value of a digit. Each iteration multiplies the accumulated result by 10 and adds the next digit.

The original sample demonstrates this with a dynamically allocated character buffer and scanf_s. That illustrates the conversion loop, but it risks signed overflow and leaks the allocation. scanf_s with a string token also does not preserve leading whitespace. The following revised C++17 version uses getline, string_view and explicit range checks.

## Complete checked implementation

```cpp
#include <iostream>
#include <limits>
#include <optional>
#include <string>
#include <string_view>

std::optional<int> parse_atoi(std::string_view s) {
    auto white = [](char c) { return c == ' ' || (c >= '\t' && c <= '\r'); };
    std::size_t i = 0;
    while (i < s.size() && white(s[i])) ++i;
    bool negative = false;
    if (i < s.size() && (s[i] == '+' || s[i] == '-'))
        negative = s[i++] == '-';
    if (i == s.size() || s[i] < '0' || s[i] > '9') return std::nullopt;
    using U = unsigned int;
    const U limit = negative ? U(0) - U(std::numeric_limits<int>::min())
                             : U(std::numeric_limits<int>::max());
    U value = 0;
    while (i < s.size() && s[i] >= '0' && s[i] <= '9') {
        U digit = U(s[i++] - '0');
        if (value > (limit - digit) / 10) return std::nullopt;
        value = value * 10 + digit;
    }
    if (negative && value == limit) return std::numeric_limits<int>::min();
    return negative ? -static_cast<int>(value) : static_cast<int>(value);
}

int main() {
    std::string input;
    std::getline(std::cin, input);
    if (auto number = parse_atoi(input)) std::cout << *number << '\n';
    else std::cerr << "Invalid or out of range\n";
}
```

Unlike atoi itself, parse_atoi reports malformed and out-of-range input using std::optional. It accepts a digit prefix (for example "  -42xyz" → −42). Checking the maximum before multiplying avoids signed integer overflow, including the asymmetric minimum int value. If all trailing characters must be valid, add an explicit check for i == s.size().

## Example results

### No sign: positive integer

![Original output for unsigned decimal input](https://user-images.githubusercontent.com/40765022/183655415-9292426b-85e0-4f5a-8a85-b8de01a3104e.png)

### Minus sign: negative integer

![Original output for negative decimal input](https://user-images.githubusercontent.com/40765022/183655481-86186eb4-456a-4023-b893-16bd89c724e0.png)

Try "123", "+56", "-78", "  -42xyz", and "abc". Expect 123, 56, −78, −42, and an error respectively. Also test the largest/smallest int and adjacent out-of-range decimal strings on your platform.

For production code, std::from_chars provides an efficient conversion API with error information. It does not automatically skip whitespace or accept a leading plus sign for integers, so implement the desired input grammar explicitly.
