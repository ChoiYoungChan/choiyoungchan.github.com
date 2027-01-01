---
layout: single
lang: en
locale: en-US
title: "Interfaces in standard C++: pure virtual functions and polymorphism"
excerpt: "Define a behavior contract and implement it with an abstract base class."
description: "Define a behavior contract and implement it with an abstract base class."
permalink: /en/cpp/interface/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-08
last_modified_at: 2027-01-01
---

## What is an interface?

An interface names a set of operation signatures that implementers must provide. Languages such as C# and Java offer dedicated interface declarations. Standard C++ expresses this using abstract base classes with pure virtual methods; the __interface syntax in the original example is a Microsoft-specific extension, not portable C++.

See [C# interfaces](https://choiyoungchan.github.io/c%20sharp/interface/) for the corresponding language feature.

## Portable implementation

```cpp
#include <iostream>

struct ITest {
    virtual ~ITest() = default;
    virtual void ShowText() const = 0;
};

struct TestCpp : ITest {
    void ShowText() const override {
        std::cout << "Test Interface in C++\n";
    }
};

struct MainTest {
    void ShowInfo(const ITest& test) const { test.ShowText(); }
};

int main() {
    MainTest mainTest;
    TestCpp testCpp;
    mainTest.ShowInfo(testCpp);
}
```

ITest defines a pure virtual ShowText method using = 0. TestCpp implements it; override lets the compiler confirm that the signature matches. MainTest consumes the interface through a const reference rather than coupling itself to the concrete implementation. The expected output is:

    Test Interface in C++

An abstract class cannot be instantiated directly. Multiple derived implementations can be supplied to the same consumer, which supports unit testing by allowing a fake implementation.

## Ownership and access

A reference expresses non-null, non-owning access during the call. Use a pointer only when nullability or pointer semantics are required; validate a nullable pointer. A virtual base destructor ensures proper destruction if derived instances are owned via a base pointer. Avoid adding concrete data or unrelated operations to an interface unless the contract genuinely requires them.
