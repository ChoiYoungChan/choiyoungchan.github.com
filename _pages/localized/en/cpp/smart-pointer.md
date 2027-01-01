---
layout: single
lang: en
locale: en-US
title: "C++ smart pointers: unique_ptr, shared_ptr and weak_ptr"
excerpt: "Manage exclusive ownership, shared lifetime and non-owning observation with RAII."
description: "Manage exclusive ownership, shared lifetime and non-owning observation with RAII."
permalink: /en/cpp/smart-pointer/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-13
last_modified_at: 2027-01-01
---

## What are smart pointers?

Smart pointers are class templates with pointer-like operations whose ownership semantics help release dynamically allocated objects automatically. C++ permits explicit memory management, but RAII resources such as standard containers and smart pointers avoid many manual new/delete paths. A smart pointer prevents only the leaks its ownership contract covers.

## shared_ptr

A shared_ptr is a shared owner. Copying the owner increments the strong count; destroying or resetting one decreases it. When the last strong owner goes away, the managed object is destroyed (the control block can outlive it). End of main is not the actual condition. Cycles can keep objects alive indefinitely. make_shared constructs the object and returns an owner, commonly combining object and control-block allocation.

## unique_ptr

A unique_ptr expresses exclusive ownership. The pointer cannot be copied, but can be moved to transfer ownership. Non-owning raw pointers may still observe the object. make_unique (C++14) constructs an exclusive owner; moving it leaves the source null. Prefer this as the default when there is only one owner.

## weak_ptr

A weak_ptr observes the lifetime of an object managed by shared_ptr without keeping it alive. Use lock() to acquire a temporary shared owner if available, and check for an empty result. This can break ownership cycles; for example, a parent owns children but the child only observes the parent.

## Complete examples

```cpp
#include <cassert>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

struct TestCpp {
    std::vector<int> data = std::vector<int>(100);
    TestCpp() { std::cout << "created\n"; }
    ~TestCpp() { std::cout << "released\n"; }
    void some() { std::cout << "use like a pointer\n"; }
};

int main() {
    auto a = std::make_shared<int>(15);
    auto b = std::make_shared<int>(13);
    auto s1 = std::make_shared<std::string>("shared_ptr");
    auto s2 = std::make_shared<std::string>("Test");
    std::cout << *a << " : " << *b << '\n';
    std::cout << *s1 << " : " << *s2 << '\n';

    {
        auto owner = std::make_unique<TestCpp>();
        owner->some();
        auto moved = std::move(owner);
        assert(!owner);
    }

    auto shared = std::make_shared<std::string>("weak_ptr Test");
    std::weak_ptr<std::string> observer = shared;
    assert(shared.use_count() == 1);
    if (auto current = observer.lock()) {
        assert(shared.use_count() == 2);
        std::cout << *current << '\n';
    }
    shared.reset();
    assert(!observer.lock());
}
```

The numeric and string pairs are displayed. The unique owner's object's constructor/destructor demonstrate cleanup on leaving scope, and its vector manages the array storage itself rather than using a raw new[] and delete[]. The weak observer does not change the strong count. During lock it becomes two, then returns to one; after reset the lock fails.

## Choosing ownership and avoiding errors

| Need | Type |
| --- | --- |
| One owner | unique_ptr |
| Actual shared lifetime | shared_ptr |
| Observe shared object | weak_ptr |
| Non-owning guaranteed-live access | reference or raw pointer |

Never construct two independent shared_ptr owners around the same raw pointer: that can double-delete. Copy the existing shared_ptr to share its control block. Thread-safe reference counting does not automatically make the managed object thread-safe.

[Reference: C++ Core Guidelines, resource management](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-resource)
