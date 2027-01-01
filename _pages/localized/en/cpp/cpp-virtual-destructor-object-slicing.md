---
layout: single
lang: en
locale: en-US
title: "C++ virtual destructors and object slicing: preserve polymorphic behavior"
excerpt: "Verify deletion through base pointers, slicing, and polymorphic containers using unique_ptr."
description: "Verify deletion through base pointers, slicing, and polymorphic containers using unique_ptr."
permalink: /en/cpp/cpp-virtual-destructor-object-slicing/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:04:57 +0900
last_modified_at: 2027-01-01
---

## Derived objects through a base type

Object-oriented C++ uses a common interface to work with multiple derived types. Confusing an object's dynamic type with its storage and deletion mechanism may discard derived behavior or destroy objects incorrectly.

## 1. Virtual functions and destruction

```cpp
#include <iostream>
#include <memory>

struct Task {
    virtual ~Task() = default;
    virtual void run() const = 0;
};

struct ReportTask : Task {
    ~ReportTask() override {
        std::cout << "ReportTask destroyed\n";
    }

    void run() const override {
        std::cout << "report\n";
    }
};

int main() {
    std::unique_ptr<Task> task = std::make_unique<ReportTask>();
    task->run();
}
```

The destructor of unique_ptr<Task> uses a deletion path through a Task pointer. The virtual destructor ensures the derived destructor executes before the base destructor. The expected lines are "report" and "ReportTask destroyed".

Deleting a derived object through an ordinary base pointer whose destructor is not virtual is undefined behavior under the ordinary delete contract. Smart pointers do not automatically repair that contract.

## 2. Object slicing

```cpp
#include <cassert>
#include <string_view>

struct Base {
    virtual ~Base() = default;
    virtual std::string_view kind() const { return "base"; }
};
struct Derived : Base {
    std::string_view kind() const override { return "derived"; }
};

int main() {
    Derived d;
    Base sliced = d;
    const Base& ref = d;
    assert(sliced.kind() == "base");
    assert(ref.kind() == "derived");
}
```

This independent example uses a concrete base class. Copying d by value into sliced initializes only the Base subobject; sliced is an actual Base object. Binding a reference to d preserves the original dynamic type for virtual calls. Therefore the first assertion returns base and the second derived.

## 3. A polymorphic container

Using the Task and ReportTask types from the first example and including the vector header:

```cpp
std::vector<std::unique_ptr<Task>> tasks;
tasks.push_back(std::make_unique<ReportTask>());
for (const auto& task : tasks) task->run();
```

If the collection does not own objects, consider references or pointers whose lifetimes are guaranteed externally. shared_ptr is appropriate only when objects actually share ownership. For a base class that provides virtual functions but forbids deletion via the base pointer, consider a protected non-virtual destructor. Accessibility must agree with intended deletion paths.

## 4. Verification

- Record each derived run and destructor, using counters if appropriate.
- Check value-passing functions for accidental slicing; prefer Base& or const Base& for non-owning polymorphic access.
- Test collection deletion and movement so each object is destroyed exactly once.
- Use AddressSanitizer and compiler diagnostics, but do not substitute their output for lifetime design.

## References

- [C++ Working Draft: Destructors](https://eel.is/c++draft/class.dtor)
- [C++ Working Draft: Delete expression](https://eel.is/c++draft/expr.delete)
- [C++ Core Guidelines: hierarchies and destructors](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#c35-a-base-class-destructor-should-be-either-public-and-virtual-or-protected-and-non-virtual)
