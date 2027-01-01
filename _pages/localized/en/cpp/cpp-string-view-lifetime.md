---
layout: single
lang: en
locale: en-US
title: "C++ std::string_view: reduce copies without lifetime bugs"
excerpt: "Non-owning views, dangling references, parsing cost and AddressSanitizer verification in C++17."
description: "Non-owning views, dangling references, parsing cost and AddressSanitizer verification in C++17."
permalink: /en/cpp/cpp-string-view-lifetime/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 20:11:47 +0900
---

## Removing copies differs from removing ownership

When reading parts of strings or parsing HTTP headers, creating a fresh string with std::string::substr every time is unnecessary. C++17 std::string_view is a non-owning object that views a range of the original characters. Creating or copying the range is inexpensive, but it does not extend the source's lifetime.

| Type | Owns characters | Substring |
| --- | --- | --- |
| std::string | Yes | Creates a new string |
| std::string_view | No | References source range |
| const char* | No | Pointer alone cannot express length |

## 1. Parse key=value without copying

```cpp
#include <cassert>
#include <optional>
#include <string_view>
#include <utility>

using Pair = std::pair<std::string_view, std::string_view>;

std::optional<Pair> parse(std::string_view line) {
    const auto pos = line.find('=');
    if (pos == std::string_view::npos || pos == 0) {
        return std::nullopt;
    }
    return Pair{line.substr(0, pos), line.substr(pos + 1)};
}

int main() {
    const auto result = parse("region=us-east");
    assert(result && result->first == "region");
    assert(result->second == "us-east");
    assert(!parse("region"));
    assert(!parse("=value"));
    assert(parse("key=")->second.empty());
}
```

String literals have static storage duration, so the returned views remain valid in this example. find searches in time proportional to input length n in the worst case; forming a subview is O(1). Returning two owning strings adds copies proportional to their lengths, so views are useful in repeatedly accessed parsing paths.

## 2. Dangerous return value: a local string does not survive the function

```cpp
#include <string>
#include <string_view>

std::string_view bad() {
    std::string text(100, 'x');
    return std::string_view(text);
}
```

When the function exits, text is destroyed. The returned view references nonexistent characters, so using it is undefined behavior. Successful compilation does not make it correct.

Return std::string when ownership is required and pass a view only when the caller keeps the source alive. For storage in containers or asynchronous jobs, owning strings are usually more appropriate because the lifetime is difficult to guarantee.

## 3. Modifying the source can invalidate a view

```cpp
std::string buffer = "alpha";
std::string_view prefix = buffer;
buffer.append(10000, 'z');
// Do not read prefix here.
// Create a fresh view from the source.
prefix = buffer;
```

append can reallocate memory. Matching lexical scope alone is not enough; the storage must not move or be invalidated.

A view's data() also is not necessarily null terminated. For a C API without a length parameter, convert to an owning string or check whether the API accepts an explicit length.

## 4. Verification

Compile and test the normal path.

```sh
g++ -std=c++17 -Wall -Wextra -Wpedantic -g \
    -fsanitize=address,undefined -fno-omit-frame-pointer main.cpp -o main
./main
```

In a separate failure reproduction, call bad and read the first returned character. AddressSanitizer may detect a heap-use-after-free. Results depend on compiler optimization and runtime environment; absence of a diagnostic does not establish lifetime correctness.

Benchmark string and view parsers with identical input, repeatedly measuring allocations and wall time. With small-string optimization, differences may be small for short input, so include realistic request sizes.

## Selection criteria

- Read-only within a call: use a view.
- Asynchronous queues, caches or long-lived records: use an owning string.
- Views tied to mutable sources: document invalidation rules.
- Define ownership and lifetime contracts before optimizing copying.

## References

- [C++ draft: basic_string_view](https://eel.is/c++draft/string.view)
- [Clang AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html)
