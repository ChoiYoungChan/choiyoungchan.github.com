---
layout: single
lang: en
locale: en-US
title: "C++ RAII: safely release files, memory and locks after exceptions"
excerpt: "Tie resource acquisition and cleanup to object lifetime with file and mutex examples."
description: "Tie resource acquisition and cleanup to object lifetime with file and mutex examples."
permalink: /en/cpp/cpp-raii-resource-cleanup/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Resources beyond memory need cleanup

Opening files and acquiring mutexes creates responsibilities. Early returns and exceptions can skip manually written cleanup calls, leaving files open or other tasks waiting for locks.

Resource Acquisition Is Initialization (RAII) links acquisition to object initialization and cleanup to destruction. When a stack object leaves scope normally or during exception unwinding, its owned resource is released. This reduces duplicated cleanup logic.

## 1. File streams

```cpp
#include <fstream>
#include <stdexcept>

void write_report(const bool fail) {
    std::ofstream file("report.txt");
    if (!file) {
        throw std::runtime_error("Cannot open report");
    }

    file << "Report started\n";
    if (fail) {
        throw std::runtime_error("Report failed");
    }
    file << "Report completed\n";
    file.close();
    if (!file) {
        throw std::runtime_error("Write failed");
    }
}
```

When write_report throws, the stack-owned stream still releases its resource. The explicit close and subsequent state check on the normal path allow close errors to be detected. RAII does not automatically roll back already-written bytes or guarantee durable storage. If the file must be replaced atomically, first write a temporary file, verify the result, and then arrange an appropriate replacement operation.

## 2. RAII for mutexes

Manually pairing mutex lock and unlock is fragile. std::lock_guard acquires the mutex at initialization and releases it at destruction.

```cpp
#include <iostream>
#include <mutex>
#include <stdexcept>

std::mutex counter_mutex;
int counter = 0;

void update(bool fail) {
    std::lock_guard<std::mutex> guard(counter_mutex);
    if (fail) {
        throw std::runtime_error("update failed");
    }
    ++counter;
}

int main() {
    try {
        update(true);
    } catch (const std::exception& e) {
        std::cout << e.what() << '\n';
    }
    update(false);
    std::cout << "counter = " << counter << '\n';
}
```

With GCC or Clang, compile and run:

```bash
g++ -std=c++17 -pthread main.cpp -o app
./app
```

Expected output:

```text
update failed
counter = 1
```

The first update throws, but the guard releases the mutex during unwinding. The next update obtains it and increments the counter. The final read is in the same thread; actual concurrent readers must also follow the locking protocol.

## 3. Prefer standard RAII types

| Resource | Example handle |
| --- | --- |
| Dynamic memory | std::unique_ptr, std::vector |
| File streams | std::ifstream, std::ofstream |
| Mutex ownership | std::lock_guard, std::unique_lock |

When implementing a custom ownership type, define copy and move behavior explicitly so that no two objects release the same resource. Prefer existing handles and the Rule of Zero. Destructors should not throw; a forced process termination or crash may not run them at all, so persistent data requires an independent recovery strategy.

## Summary

RAII puts cleanup responsibility into object lifetime rather than the caller's memory. It applies to much more than pointers. Keep the lifetime and scope of ownership no larger than the operation actually needs.

## References

- [C++ Core Guidelines: R.1 Manage resources automatically using resource handles and RAII](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#Rr-raii)
- [C++ Working Draft: class destructors](https://eel.is/c++draft/class.dtor)
