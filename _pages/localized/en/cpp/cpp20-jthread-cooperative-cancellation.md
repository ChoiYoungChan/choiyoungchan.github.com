---
layout: single
lang: en
locale: en-US
title: "C++20 std::jthread and stop_token: cancel background work cooperatively"
excerpt: "Use automatic joining and a stop-aware condition variable to build a worker that can shut down."
description: "Use automatic joining and a stop-aware condition variable to build a worker that can shut down."
permalink: /en/cpp/cpp20-jthread-cooperative-cancellation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 12:30:20 +0900
last_modified_at: 2027-01-01 12:30:20 +0900
---

## Why does a background thread stay alive after the app is closed?

A worker waiting for new work can remain blocked even after a shutdown request. With std::thread, joining or detaching is the application's responsibility, and join blocks until the worker ends. C++20 std::jthread requests a stop and joins when destroyed while joinable.

## 1. Use a wait that observes a stop request

Pass a std::stop_token to a worker and use the stop-aware wait overload of condition_variable_any.

```cpp
#include <condition_variable>
#include <iostream>
#include <mutex>
#include <thread>

int main() {
    std::mutex mutex;
    std::condition_variable_any cv;
    bool ready = false;

    std::jthread worker([&](std::stop_token token) {
        std::unique_lock lock(mutex);
        bool available = cv.wait(lock, token, [&] {
            return ready;
        });
        if (!available) {
            std::cout << "stop requested\n";
            return;
        }
        std::cout << "work ready\n";
    });

    worker.request_stop();
    worker.join();
}
```

Compile with a C++20-capable compiler: `g++ -std=c++20 -pthread demo.cpp -o demo`. Because ready never becomes true, the worker observes the stop request, prints `stop requested` and exits. Even if the request arrives before the wait starts, the wait observes the stop state.

## 2. A stop request is not forced termination

A stop token communicates intent. If a function never checks the request or is trapped in noninterruptible blocking I/O, jthread destruction can still take a long time. Check cancellation periodically, use appropriate I/O timeouts or choose interruptible APIs.

## 3. Resource lifetime and locking

Declare the mutex, condition variable and ready flag before the worker, as in the example. Reverse destruction order means the worker ends before the referenced objects are destroyed. Waiting to join while holding a mutex the worker needs may deadlock. Test cancellation before waiting, during waiting and during actual processing as well as normal completion.

## Reference

- [WG21 P0660R10: Stop Token and Joining Thread](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2019/p0660r10.pdf)
