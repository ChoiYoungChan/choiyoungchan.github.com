---
layout: single
lang: en
locale: en-US
title: "C++ std::scoped_lock: prevent deadlocks when acquiring two mutexes"
excerpt: "Coordinate multiple mutex acquisitions and maintain shared invariants using C++17 scoped_lock."
description: "Coordinate multiple mutex acquisitions and maintain shared invariants using C++17 scoped_lock."
permalink: /en/cpp/cpp-scoped-lock-deadlock-prevention/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01
---

## Two accounts, two locks, one deadlock

Imagine transferring 100 from A to B while another thread transfers from B to A. If one thread owns A's mutex and waits for B and the other owns B's mutex and waits for A, neither can proceed. This is a circular wait.

RAII of individual mutexes and coordination of multiple acquisitions are distinct problems.

## 1. scoped_lock in C++17

Passing multiple mutexes to std::scoped_lock uses a deadlock-avoidance locking algorithm. The destructor releases all acquired locks on scope exit, including early returns and exceptions.

```cpp
#include <mutex>
#include <thread>
#include <cassert>

struct Account {
    std::mutex m;
    int balance;
    explicit Account(int n) : balance(n) {}
};

bool transfer(Account& from, Account& to, int amount) {
    if (&from == &to || amount <= 0) return false;
    std::scoped_lock lock(from.m, to.m);
    if (from.balance < amount) return false;
    from.balance -= amount;
    to.balance += amount;
    return true;
}

int main() {
    Account a(1000), b(1000);
    bool ok1 = false, ok2 = false;
    std::thread t1([&] { ok1 = transfer(a,b,100); });
    std::thread t2([&] { ok2 = transfer(b,a,50); });
    t1.join();
    t2.join();
    assert(ok1 && ok2);
    assert(a.balance == 950 && b.balance == 1050);
}
```

Compile with g++ -std=c++17 -pthread main.cpp -o transfer. The expected result is successful exit without assertion failure. Both transfers are performed outside the asserts, so defining NDEBUG does not remove the transfers. The final balances are 950 and 1050, and the total remains 2000.

## 2. Design the locked region

- Never pass the same non-recursive mutex twice. The self-transfer check avoids that here.
- Avoid network requests or unknown callbacks under a lock: the callback can acquire another lock or block indefinitely.
- Every path reading or updating the shared state must follow the same locking protocol. A scoped_lock in one function cannot protect unsynchronized code elsewhere.
- In production financial arithmetic, also validate integer ranges and overflow; this example uses small values to isolate synchronization.

Use lock_guard for a single lock. If a condition variable needs unlock and reacquisition, consider unique_lock. scoped_lock cannot eliminate cycles involving unrelated external resources. Test both transfer directions and self-transfers; assert total funds remain constant and schedule repeated concurrent calls under a race detector.

## References

- [C++ Core Guidelines: concurrency](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-concurrency)
- [Manage resources with RAII](/cpp/cpp-raii-resource-cleanup/)
