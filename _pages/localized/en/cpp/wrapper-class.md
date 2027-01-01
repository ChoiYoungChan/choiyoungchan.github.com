---
layout: single
lang: en
locale: en-US
title: "C++ wrapper classes: encapsulation, invariants and operator overloads"
excerpt: "Wrap primitive values with validation and a consistent interface while preserving invariants."
description: "Wrap primitive values with validation and a consistent interface while preserving invariants."
permalink: /en/cpp/wrapper-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-10-08
last_modified_at: 2027-01-01
---

## What is a wrapper class?

A wrapper encapsulates a primitive value, resource or existing class to supply a higher-level API. Typical uses include abstraction, functionality extension, resource ownership, validation, and compatibility adapters for external APIs.

A wrapper can hide its data, expose controlled methods, overload operators and use templates for reusable implementations. It is valuable when it expresses a real invariant, not merely when it puts a primitive in a class.

## Example: nonnegative IntWrapper

```cpp
#include <iostream>
#include <stdexcept>
#include <limits>

class IntWrapper {
    int value = 0;
public:
    explicit IntWrapper(int val = 0) { setValue(val); }

    void setValue(int val) {
        if (val < 0) throw std::invalid_argument("Value cannot be negative!");
        value = val;
    }
    int getValue() const { return value; }

    IntWrapper operator+(const IntWrapper& other) const {
        if (other.value > std::numeric_limits<int>::max() - value)
            throw std::overflow_error("Addition overflow");
        return IntWrapper(value + other.value);
    }

    friend std::ostream& operator<<(std::ostream& os, const IntWrapper& obj) {
        return os << obj.value;
    }

    friend std::istream& operator>>(std::istream& is, IntWrapper& obj) {
        int candidate;
        if (is >> candidate) {
            if (candidate < 0) is.setstate(std::ios::failbit);
            else obj.setValue(candidate);
        }
        return is;
    }
};

int main() {
    try {
        IntWrapper a(10), b;
        b.setValue(20);
        auto c = a + b;
        std::cout << a << ", " << b << ", " << c << '\n';
        IntWrapper d;
        std::cout << "Enter a nonnegative value: ";
        if (std::cin >> d) std::cout << d << '\n';
        else std::cerr << "Invalid input\n";
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
    }
}
```

The original wrapper checked only setValue; direct construction and stream extraction could create invalid negative state. This implementation validates construction, checks integer overflow before addition and reads input into a temporary before modifying the object. An invalid stream input sets failbit and leaves the object intact.

Expected values printed before prompting are 10, 20, 30. Try 42, −1 and nonnumeric input. The last two fail without storing a negative or invalid value. Also test addition at the maximum int limit.

## Practical design

- Make converting constructors explicit when unintended implicit conversion is undesirable.
- Preserve invariants across every constructor, assignment, mutation and deserialization path.
- Follow ordinary operator conventions: + returns a new value, while stream extraction reports failure through stream state.
- For a resource wrapper, use RAII and define copy/move ownership or rely on existing smart handles.
- Measure overhead rather than assuming a wrapper is intrinsically free. Small abstractions may optimize away, but dynamic allocation or indirection can remain.
