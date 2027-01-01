---
layout: single
lang: en
locale: en-US
title: "Singleton Pattern in C++: unique instance, lifetime and thread safety"
excerpt: "Compare local-static and mutex-backed singleton approaches, and understand global-state costs."
description: "Compare local-static and mutex-backed singleton approaches, and understand global-state costs."
permalink: /en/design-pattern/singleton/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-27
last_modified_at: 2027-01-01 23:00:00 +0900
---

## What is Singleton?

Singleton constrains a class to one instance within a defined process or scope and provides an access point. It is useful when one shared service is genuinely required, like a configuration registry or logging coordinator.

## Benefits and costs

A single object can avoid duplicated setup and storage, coordinate shared state, and make access straightforward. However, global access can hide dependencies, couple modules, make tests order-dependent and introduce thread-safety or lifecycle problems. A singleton DB connection is not automatically better than a connection pool.

Use interfaces, explicit dependency injection and scoped lifetimes. Initialization safety and subsequent concurrent use are separate: C++11 guarantees initialization of function-local static objects, not thread safety of their mutable methods. Synchronize shared state only where needed.

## C++ examples

### Basic local static

```cpp
#include <iostream>

class Singleton {
private:
    // Private constructor prevents external construction.
    Singleton() {
        std::cout << "Singleton constructed" << std::endl;
    }

    // Delete copying to prevent duplicate instances.
    Singleton(const Singleton&) = delete;
    Singleton& operator=(const Singleton&) = delete;

public:
    // Return the sole instance from a static method.
    static Singleton& getInstance() {
        // Local static initialization is thread-safe (C++11+).
        static Singleton instance;
        return instance;
    }

    void doSomething() {
        std::cout << "Singleton::doSomething() called" << std::endl;
    }
};

int main() {
    // Access the singleton through getInstance().
    Singleton& instance1 = Singleton::getInstance();
    instance1.doSomething();

    Singleton& instance2 = Singleton::getInstance();
    instance2.doSomething();

    // Both references denote the same object.
    if (&instance1 == &instance2) {
        std::cout << "instance1 and instance2 refer to the same object." << std::endl;
    }

    return 0;
}
```

### Static member and mutex

The original manual pointer example could leave a dangling pointer after deletion. This C++11-style alternative uses RAII; every access locks the mutex, so it is usually less attractive than a local static.

```cpp
#include <iostream>
#include <memory>
#include <mutex>

class Singleton {
    Singleton() = default;
    Singleton(const Singleton&) = delete;
    Singleton& operator=(const Singleton&) = delete;
    static std::unique_ptr<Singleton> instance;
    static std::mutex mutex;
public:
    static Singleton& getInstance() {
        std::lock_guard<std::mutex> lock(mutex);
        if (!instance) instance.reset(new Singleton());
        return *instance;
    }
    ~Singleton() = default;
};
std::unique_ptr<Singleton> Singleton::instance;
std::mutex Singleton::mutex;
int main() {
    auto& a = Singleton::getInstance();
    auto& b = Singleton::getInstance();
    std::cout << std::boolalpha << (&a == &b) << '\n';
}
```

### Meyers Singleton with explicit move prevention

```cpp
#include <iostream>

class Singleton {
private:
    // Private constructor prevents external creation.
    Singleton() {
        std::cout << "Singleton constructed" << std::endl;
    }

    // Delete copy constructor
    Singleton(const Singleton&) = delete;

    // Delete copy assignment
    Singleton& operator=(const Singleton&) = delete;

    // Delete move constructor
    Singleton(Singleton&&) = delete;

    // Delete move assignment
    Singleton& operator=(Singleton&&) = delete;

public:
    // Static accessor for the unique instance
    static Singleton& getInstance() {
        static Singleton instance; // Function-local static is the key.
        return instance;
    }

    void doSomething() {
        std::cout << "Singleton::doSomething() called" << std::endl;
    }

    // The destructor can be private if needed;
    // the default destructor is usually sufficient.
    ~Singleton() {
        std::cout << "Singleton destroyed" << std::endl;
    }
};

int main() {
    // Access the singleton through getInstance()
    Singleton& instance1 = Singleton::getInstance();
    instance1.doSomething();

    Singleton& instance2 = Singleton::getInstance();
    instance2.doSomething();

    // Both references denote the same object
    if (&instance1 == &instance2) {
        std::cout << "instance1 and instance2 refer to the same object." << std::endl;
    }

    return 0;
}
```

## Verification

Compile each as a separate program (C++11 or later). Check that all calls refer to the same address, then test concurrent initialization and mutable operations independently. Avoid depending on destruction order across translation units. In services, prefer injecting an instance from the composition root when global uniqueness is unnecessary.
