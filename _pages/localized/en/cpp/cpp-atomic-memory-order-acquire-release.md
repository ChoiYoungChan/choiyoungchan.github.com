---
layout: single
lang: en
locale: en-US
title: "C++ std::atomic memory ordering: relaxed versus acquire-release"
excerpt: "Explore atomic operations, happens-before and release/acquire message publication with executable C++ examples."
description: "Explore atomic operations, happens-before and release/acquire message publication with executable C++ examples."
permalink: /en/cpp/cpp-atomic-memory-order-acquire-release/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Does an atomic variable make every shared value safe?

Concurrent reads and writes of shared objects must follow the C++ memory model. An atomic type guarantees atomic operations on that object, not automatic synchronization of unrelated ordinary variables. The memory_order argument defines what ordering the operation guarantees. Choose it based on your program's invariant, rather than CPU-specific assumptions.

## 1. Relaxed ordering for an independent statistics counter

```cpp
#include <atomic>
#include <cassert>
#include <thread>

int main() {
    std::atomic<int> count{0};
    auto work = [&] {
        for (int i = 0; i < 10000; ++i)
            count.fetch_add(1, std::memory_order_relaxed);
    };
    std::thread a(work), b(work);
    a.join();
    b.join();
    assert(count.load(std::memory_order_relaxed) == 20000);
}
```

Even with relaxed ordering, fetch_add is an atomic read-modify-write operation. Each thread contributes 10,000 increments, and join waits for their completion. The expected count is 20,000. There is no dependent payload whose publication the counter must signal, so relaxed is sufficient here.

A relaxed load used as a progress indicator may see an intermediate value, and it does not certify that unrelated buffers are ready.

## 2. Publish data from a producer to a consumer

```cpp
#include <atomic>
#include <cassert>
#include <thread>

int main() {
    int payload = 0;
    std::atomic<bool> ready{false};

    std::thread producer([&] {
        payload = 42;
        ready.store(true, std::memory_order_release);
    });
    std::thread consumer([&] {
        while (!ready.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        assert(payload == 42);
    });

    producer.join();
    consumer.join();
}
```

If the acquire load observes the true value written by the release store, the operations synchronize-with each other. The ordinary write to payload is sequenced before the release, and the ordinary read is sequenced after the acquire. Transitivity establishes happens-before.

| Producer | Consumer |
| --- | --- |
| Write payload = 42 | Wait for ready |
| Release: ready = true | Acquire: observe true |
| No more writes | Read payload |

This is one-shot publication: only one producer writes payload, and it never modifies that value afterwards. Reusable buffers and multiple producers need an additional protocol, ownership transfer or a lock.

## 3. What if both operations use relaxed?

The ready operations remain atomic, but there is no synchronizes-with relationship connecting the non-atomic payload accesses. The resulting data race has undefined behavior. Passing a test on a particular CPU does not make the program portable or safe.

The default sequentially consistent ordering gives stronger guarantees, including a single total order for the sequentially consistent operations subject to its specified constraints. Relax an operation only after establishing which data it protects and measuring a real bottleneck.

## 4. Validation and limitations

```sh
g++ -std=c++17 -O1 -g -fsanitize=thread main.cpp -pthread -o main
./main
```

ThreadSanitizer can detect races reached during dynamic execution. A clean run is not proof: schedules may be missed, and a logically incorrect protocol can be race-free. The yield loop in this example is educational; for sustained waiting consider C++20 atomic wait/notify or a condition_variable with a predicate.

## References

- [C++ Working Draft: order and consistency](https://eel.is/c++draft/atomics.order)
- [C++ Working Draft: data races](https://eel.is/c++draft/intro.races)
- [Clang ThreadSanitizer](https://clang.llvm.org/docs/ThreadSanitizer.html)
