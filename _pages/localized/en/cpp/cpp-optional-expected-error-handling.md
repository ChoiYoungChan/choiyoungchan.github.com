---
layout: single
lang: en
locale: en-US
title: "C++ std::optional and std::expected: distinguish absence from errors"
excerpt: "Explore optional in C++17 and expected in C++23, integer parsing, and how to choose return contracts."
description: "Explore optional in C++17 and expected in C++23, integer parsing, and how to choose return contracts."
permalink: /en/cpp/cpp-optional-expected-error-handling/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:00:00 +0900
last_modified_at: 2027-01-01 11:00:18 +0900
---

## Why returning -1 on failure is problematic

Suppose an integer parser returns -1 when conversion fails. Since "-1" is a valid integer, the caller cannot distinguish success from failure using only that value. Express the absence of a value, a specific error, and a normal result using types.

## 1. Absence of a value: std::optional

```cpp
#include <array>
#include <optional>
#include <string_view>

std::optional<int> find_index(std::string_view name) {
    const std::array<std::string_view, 3> names{"alpha", "beta", "gamma"};
    for (int i = 0; i < static_cast<int>(names.size()); ++i)
        if (names[i] == name) return i;
    return std::nullopt;
}
```

```cpp
auto pos = find_index("beta");
if (pos) {
    // *pos == 1
}
```

Optional is clear when absence is a normal outcome, for example a dictionary lookup that does not need a precise reason for failure. Dereferencing an empty optional violates its preconditions, so check first. The value() accessor throws an exception if the value is missing.

## 2. Return an error reason: std::expected

The C++23 standard library's expected<T,E> distinguishes a value from an error. Here is an integer parser using std::from_chars.

```cpp
#include <charconv>
#include <expected>
#include <string_view>
#include <system_error>
#include <cassert>

enum class ParseError { Empty, Invalid, OutOfRange };

std::expected<int, ParseError> parse_int(std::string_view text) {
    if (text.empty()) return std::unexpected(ParseError::Empty);
    int result = 0;
    auto first = text.data();
    auto last = first + text.size();
    const auto r = std::from_chars(first, last, result);
    if (r.ec == std::errc::result_out_of_range)
        return std::unexpected(ParseError::OutOfRange);
    if (r.ec != std::errc{} || r.ptr != last)
        return std::unexpected(ParseError::Invalid);
    return result;
}

int main() {
    assert(parse_int("-1").value() == -1);
    assert(parse_int("0").value() == 0);
    assert(parse_int("12abc").error() == ParseError::Invalid);
    assert(parse_int("").error() == ParseError::Empty);
    assert(parse_int("999999999999999999999999999").error()
           == ParseError::OutOfRange);
}
```

For integer parsing, from_chars does not skip leading whitespace. Define a separate trimming policy if you allow surrounding whitespace. You need a C++23 compiler and standard library supporting expected.

## 3. Selection criteria

| Type or method | Suitable situation |
|---|---|
| optional | A value may be absent and the reason does not matter |
| expected | The caller must distinguish different anticipated failures |
| exception | Failure propagation across call boundaries under the exception policy |
| sentinel | An external contract explicitly specifies a unique value |

Representing all failures as optional loses information. On the other hand, a complex error enum is unnecessary for every simple lookup.

## 4. Testing

Cover boundary values, negative values, mixed characters, whitespace, empty strings, and numeric overflow. Confirm both success and failure paths at the caller. A return type that expresses errors is useful only when callers check it.

## References

- [C++ working draft: optional](https://eel.is/c++draft/optional)
- [C++ working draft: expected](https://eel.is/c++draft/expected)
- [C++ working draft: from_chars](https://eel.is/c++draft/charconv.from.chars)
