---
layout: single
lang: en
locale: en-US
title: "C++ try, throw and catch: exception handling and recovery boundaries"
excerpt: "Handle runtime failures with typed exceptions and understand cleanup and performance limits."
description: "Handle runtime failures with typed exceptions and understand cleanup and performance limits."
permalink: /en/cpp/try-catch/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-16
last_modified_at: 2027-01-01
---

## What is an exception?

A C++ exception is a value explicitly thrown to report a failure or exceptional condition. It is different from a syntax error and is not a catch-all for undefined behavior. C programs commonly use status codes, while C++ also offers try/throw/catch.

A try block encloses operations whose exceptions a caller wants to handle. throw initiates propagation of an exception object. A matching catch receives that exception; catch by const reference to avoid copies or slicing.

## Runnable example

```cpp
#include <iostream>
#include <stdexcept>

int divide(int a, int b) {
    if (b == 0) throw std::invalid_argument("division by zero");
    return a / b; // small illustrative integer inputs
}

int main() {
    for (int divisor : {2, 0, 5}) {
        try {
            std::cout << divide(10, divisor) << '\n';
        } catch (const std::invalid_argument& e) {
            std::cerr << "Invalid input: " << e.what() << '\n';
        } catch (const std::exception& e) {
            std::cerr << "Unexpected failure: " << e.what() << '\n';
        }
    }
}
```

The expected results include 5, an invalid-division message, and 2. The exact display interleaving can vary because stdout and stderr are separate streams. The loop continues after recovering from the known failure. More specific exception types should precede base-class catches.

## Recovery is not automatic rollback

Stack unwinding destroys constructed automatic objects (RAII). It does not undo arbitrary database changes, sent messages or overwritten files. Use transactions and scope-bound resource handles where rollback is required. A server may catch exceptions at an individual request boundary so one failed request does not terminate unrelated work, but must preserve logging and invariants.

## Performance and choice

On many implementations a successful try path avoids per-operation overhead, while throwing and unwinding can be expensive. Measure real workloads rather than assuming every try block harms speed. Use input validation and error values for expected frequent failures where suitable; reserve exceptions for meaningful failure propagation. Do not silently swallow unknown exceptions or rely on catch to recover from memory corruption.
