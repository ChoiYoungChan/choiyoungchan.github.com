---
layout: single
lang: en
locale: en-US
title: "C++ std::variant and std::visit: handle multiple value types safely"
excerpt: "Explore the C++17 tagged union, exhaustive visitors and valueless state with examples."
description: "Explore the C++17 tagged union, exhaustive visitors and valueless state with examples."
permalink: /en/cpp/cpp-variant-visit-tagged-union/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:37:17 +0900
last_modified_at: 2027-01-01
---

## When one value may have several concrete types

A configuration setting can be an integer, string or Boolean. A base class hierarchy is one option, but if the set of alternatives is known at compile time, C++17 std::variant is a type-safe union which tracks the active alternative.

## 1. Inspect a value and apply a visitor

```cpp
#include <variant>
#include <string>
#include <iostream>
#include <cassert>

using Setting = std::variant<int, std::string, bool>;

template <class... Ts>
struct Overloaded : Ts... {
    using Ts::operator()...;
};
template <class... Ts>
Overloaded(Ts...) -> Overloaded<Ts...>;

int main() {
    Setting value = std::string("dark");
    assert(std::holds_alternative<std::string>(value));

    std::visit(Overloaded{
        [](int n) { std::cout << "number:" << n << '\n'; },
        [](const std::string& s) { std::cout << "text:" << s << '\n'; },
        [](bool b) { std::cout << "flag:" << b << '\n'; }
    }, value);

    if (const auto* ptr = std::get_if<std::string>(&value))
        assert(*ptr == "dark");
}
```

std::get<T> throws bad_variant_access when T is not active. std::get_if<T> returns a pointer or nullptr. std::visit is useful when each alternative has its own handling. Every supported alternative combination must produce a compatible return type; the handlers above all return void. A string object is constructed explicitly to avoid ambiguous or unintended conversions.

Expected output:

    text:dark

## 2. Adding another alternative

Adding double to Setting requires reconsidering the visitor. Missing a dedicated double overload is not necessarily a compile error: an implicit conversion may select an existing overload. For exact exhaustiveness, inspect the precise type in a generic visitor and provide a compile-time diagnostic for unhandled types.

variant reserves space for its largest alternative and a discriminator. A string's dynamic allocation is separate. Replacing polymorphism with variant does not automatically improve memory use or speed; measure using representative data.

## 3. Exceptional and empty states

Some throwing type changes can make variant valueless_by_exception. Check the move/replace contracts of the alternatives and account for exceptional states. If "no value" is an ordinary state, add std::monostate or wrap the variant in optional. Default construction ordinarily value-initializes the first alternative rather than producing emptiness.

## 4. Compare designs and test

| Design | Choose when |
| --- | --- |
| variant | Alternative set fixed at compile time |
| virtual hierarchy | Open set of derived types with a common behavior interface |
| any | A general type holder with explicit runtime checks |

Test creating and replacing each alternative, wrong get calls, visitor results, valueless handling when appropriate, and compatibility of serialized values after changing the type set.

## References

- [C++ Working Draft: variant](https://eel.is/c++draft/variant)
- [C++ Working Draft: variant visitation](https://eel.is/c++draft/variant.visit)
