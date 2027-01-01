---
layout: single
lang: en
locale: en-US
title: "Synchronous versus asynchronous work in C++ with std::future"
excerpt: "Compare blocking calls, asynchronous tasks, futures, responsiveness and dependency ordering."
description: "Compare blocking calls, asynchronous tasks, futures, responsiveness and dependency ordering."
permalink: /en/cpp/synchronous-asynchronous/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-01-28
last_modified_at: 2027-01-01
---

## Synchronous and asynchronous execution

A synchronous call waits for completion before returning to its caller. An asynchronous operation allows the caller to continue while completion is delivered later via an event, callback, promise/future or polling. Asynchronous execution need not use a dedicated OS thread: the execution mechanism depends on the API.

[Related: synchronous and asynchronous work in C#](https://choiyoungchan.github.io/c%20sharp/synchronous-asynchronous/).

## Execution sequence

Synchronous: request → wait → receive result → next task. Asynchronous: request → continue independent work → receive completion → consume result when required.

![Original comparison diagram for synchronous and asynchronous work](https://github.com/user-attachments/assets/b84ceb6e-b6ae-4a01-b950-4f3d4a7d44a2)

## Benefits and costs

| | Synchronous | Asynchronous |
| --- | --- | --- |
| Advantage | Simple, explicit completion order | Responsive UI, overlap I/O and work |
| Cost | Calling thread waits | More complex coordination and errors |
| Use case | Ordered, short operations | Loading large files, network requests, SDK initialization |

A waiting thread does not imply the whole CPU is idle. Other threads or processes can execute. Asynchronous tasks still require explicit ordering when one depends on another, while parallel execution may involve multiple cores.

## C++ example

```cpp
#include <iostream>
#include <future>
#include <chrono>
#include <thread>

int long_operation(int x) {
    std::this_thread::sleep_for(std::chrono::seconds(2));
    return x * 2;
}

int main() {
    std::cout << "Start synchronous\n";
    int immediate = long_operation(5);
    std::cout << "Result: " << immediate << '\n';

    std::cout << "Start asynchronous\n";
    auto result = std::async(std::launch::async, long_operation, 5);
    std::cout << "Doing other work...\n";
    std::cout << "Result: " << result.get() << '\n';
    std::cout << "End\n";
}
```

The synchronous branch prints its result after about two seconds. The asynchronous branch can print "Doing other work..." while the same operation runs. get() waits if necessary and retrieves the result or propagates a stored exception. std::launch::async explicitly requests asynchronous execution; the default policy may choose deferred execution instead. A future is not a general cancellation handle, and destruction of some async-launched futures can block.

For UI programs, avoid updating UI-owned objects from worker threads unless the framework permits it. Return completion to the UI thread and design lifetime, cancellation and timeout semantics. Benchmark elapsed time and responsiveness separately.
