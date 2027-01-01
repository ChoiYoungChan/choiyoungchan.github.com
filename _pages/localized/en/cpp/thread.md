---
layout: single
lang: en
locale: en-US
title: "C++ threads: concurrency, mutex locking and lifecycle"
excerpt: "Learn to run multiple tasks, protect shared resources and join worker threads."
description: "Learn to run multiple tasks, protect shared resources and join worker threads."
permalink: /en/cpp/thread/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-11-08
last_modified_at: 2027-01-01
---

## What is a thread?

A thread is a flow of execution within a process. Threads share process resources such as code, heap and global data while maintaining their own execution state and stack. Concurrency means overlapping progress; parallelism means simultaneous execution, which may occur on multicore hardware.

## Benefits and drawbacks

Threads help keep a UI responsive, distribute independent CPU work, and exchange data through shared memory. Costs include context switching, races, deadlocks and difficult reproduction of scheduling bugs. Too many threads can reduce throughput. Synchronization tools include mutexes, semaphores, atomics and condition variables.

Applications include GUI background operations, network request handling, parallel computation, game logic, rendering and audio processing. Framework-specific threading rules still apply.

## Example

```cpp
#include <iostream>
#include <thread>
#include <chrono>
#include <mutex>

std::mutex mtx;

void worker_thread(int id) {
    for (int i = 0; i < 5; ++i) {
        {
            std::lock_guard<std::mutex> lock(mtx);
            std::cout << "Thread " << id << ": Count " << i << '\n';
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }
}

int main() {
    std::thread t1(worker_thread, 1);
    std::thread t2(worker_thread, 2);
    {
        std::lock_guard<std::mutex> lock(mtx);
        std::cout << "Main thread continues...\n";
    }
    t1.join();
    t2.join();
    std::cout << "All threads finished.\n";
}
```

Compile using g++ -std=c++17 -pthread main.cpp -o app. Two worker threads each print counts 0 through 4. The main message may occur between worker lines. Locking all concurrent output paths keeps independent messages from interleaving, while releasing the lock before sleeping allows other threads to progress. join waits for both workers before the final message.

## Common failure modes

- Unsynchronized conflicting accesses to the same memory location, at least one non-atomic write, create a C++ data race and undefined behavior.
- Deadlocks arise from cyclic waiting. Adopt consistent lock ordering or scoped_lock for multiple locks; a timeout alone does not prove correctness.
- Excessive thread creation causes scheduling overhead; use a bounded pool for recurring work.
- Destroying a joinable std::thread calls std::terminate. Join or deliberately manage lifetime safely; C++20 jthread offers joining RAII.
- Limit shared global state and protect all relevant read/write paths, not just writes.

Use deterministic unit tests where possible, stress runs and ThreadSanitizer for race evidence; no dynamic detector covers every execution.
