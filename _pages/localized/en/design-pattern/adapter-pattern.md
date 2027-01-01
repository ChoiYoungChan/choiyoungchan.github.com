---
layout: single
lang: en
locale: en-US
title: "Adapter pattern in C++: connect incompatible interfaces"
excerpt: "Integrate a legacy service behind the expected interface without modifying its implementation."
description: "Integrate a legacy service behind the expected interface without modifying its implementation."
permalink: /en/design-pattern/adapter-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-02-25
last_modified_at: 2027-01-01
---

## What is the Adapter pattern?

When an existing system and a new system expose incompatible interfaces, directly plugging them together may be impossible. Adapter is a structural pattern introducing a translating layer that implements the interface expected by the client and delegates to the existing implementation.

This supports integration without changing legacy or third-party code, reuse, compatibility, and cleaner dependency boundaries.

## Participants

- Client: code depending on the expected Target interface.
- Target: interface the client calls.
- Adaptee: existing API or class with an incompatible contract.
- Adapter: implements Target and delegates/translates to Adaptee.

The object adapter uses composition; an inheritance-based class adapter is another option in suitable languages, but often couples more tightly to the adaptee.

## C++ example

```cpp
#include <iostream>

class Target {
public:
    virtual ~Target() = default;
    virtual void Request() const {
        std::cout << "Target: default request\n";
    }
};

class Adaptee {
public:
    void SpecificRequest() const {
        std::cout << "Adaptee: old-system request\n";
    }
};

class Adapter final : public Target {
    const Adaptee& adaptee_;
public:
    explicit Adapter(const Adaptee& a) : adaptee_(a) {}

    void Request() const override {
        std::cout << "Adapter converting... ";
        adaptee_.SpecificRequest();
    }
};

void Client(const Target& service) {
    service.Request();
}

int main() {
    Adaptee oldSystem;
    Adapter adapter(oldSystem);
    Client(adapter);
}
```

Client depends on Target. Adapter translates Request into SpecificRequest; the original Adaptee requires no changes. The output is:

    Adapter converting... Adaptee: old-system request

The original sample manually allocated the objects and transferred a raw pointer. This version uses stack lifetime and an explicit non-null borrowed const reference. oldSystem outlives adapter. If the adapter should own the service, use an owning member, unique_ptr or intentionally shared_ptr. Do not return an adapter holding a reference to a short-lived adaptee.

## Tradeoffs and applications

Adapters can reduce client dependence on vendor APIs and allow compatibility changes in one place. A translating layer adds code and may add overhead, but the larger challenge is semantic translation: error codes, units, timeouts, ownership, cancellation and side effects may differ even if the method signatures can be mapped.

Typical cases: legacy data APIs to a modern repository interface, payment-provider APIs (such as PayPal or Stripe) to an internal gateway, or differences between Windows/Linux network interfaces. Keep conversion logic at the boundary and test both normal and failure cases against a fake or controlled backend. For financial and network operations, do not confuse method translation with automatic equivalence of guarantees such as exactly-once processing.
