---
layout: single
lang: en
locale: en-US
title: "Delegates and callbacks in C++: function pointers and callable objects"
excerpt: "Represent functions as values, with a simple typed callback example."
description: "Represent functions as values, with a simple typed callback example."
permalink: /en/cpp/delegate/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-12
last_modified_at: 2027-01-01
---

## What is a delegate?

A delegate represents a callable operation as a value. It is often used to invoke a callback after work completes or to signal completion of asynchronous processing. C++ has no built-in delegate keyword like C#; function pointers, callable objects and library abstractions provide similar functionality.

Related material: [Unity delegates](https://choiyoungchan.github.io/unity%20code/unity-delegate/) and [C# delegates](https://choiyoungchan.github.io/c%20sharp/delegate/).

## Basic example: typed function pointer

```C++
#include <iostream>

// Define the function signature for the delegate
typedef void (*MyDelegate)(int);

// Define a function that will be called by the delegate
void foo(int x) {
    std::cout << "foo(" << x << ")" << std::endl;
}

int main() {
    // Declare a variable to hold the delegate function pointer
    MyDelegate delegate = nullptr;

    // Set the delegate to point to the foo function
    delegate = &foo;

    // Call the delegate, which will call the foo function
    delegate(123);

    return 0;
}
```

MyDelegate describes functions taking an int and returning void. After assigning &foo, delegate(123) calls foo and prints foo(123). Check for nullptr before invoking a nullable callback. A raw function pointer cannot store captured state.

## Callables with state

A C++11 or newer lambda can capture state. std::function<void(int)> can store compatible copyable callable objects, including capturing lambdas. For example:

    std::function<void(int)> callback = [bias = 10](int x) {
        std::cout << x + bias << '\n';
    };
    if (callback) callback(5); // 15

Include the functional and iostream headers; the capture initializer requires C++14. A template taking a callable may avoid type-erasure overhead when its concrete type is known. In asynchronous use, ensure references captured by callbacks outlive the callback itself; copying required values may be preferable.

A callback is not automatically asynchronous. The execution context depends on the code that invokes it.
