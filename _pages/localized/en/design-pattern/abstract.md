---
layout: single
lang: en
locale: en-US
title: "Abstraction in C++ design patterns: abstract classes, interfaces and composition"
excerpt: "Learn abstraction as a design principle, related patterns, benefits, costs and virtual dispatch."
description: "Learn abstraction as a design principle, related patterns, benefits, costs and virtual dispatch."
permalink: /en/design-pattern/abstract/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-07-23
last_modified_at: 2027-01-01 23:00:00 +0900
---

## What is abstraction?

“Abstract Pattern” is not a precisely defined standard pattern. Abstraction is a core idea in object-oriented design, focusing on essential behavior while hiding irrelevant implementation details.

In C++, an abstract class has a pure virtual final overrider and cannot be instantiated; it may also have concrete methods and data. A C++ interface is a convention, often a class of pure virtual operations plus a virtual destructor; other languages provide interface constructs with their own rules.

## Related patterns

- Abstract Factory creates related product families through a common contract.
- Factory Method delegates construction to subclasses or overridden methods.
- Template Method defines the skeleton of an algorithm while subclasses implement selected steps.
- Strategy encapsulates interchangeable algorithms behind a shared contract.

## Benefits and limitations

Depending on an abstraction can improve flexibility, reuse, readability and maintainability. Too much abstraction increases indirection and debugging cost. Dynamic virtual dispatch may introduce overhead; measure performance instead of assuming it matters. Changing a base interface can affect every implementer. Prefer composition when inheritance is unnecessary.

## C++ example

```cpp
#include <iostream>

class Shape { // abstract class
public:
    virtual void draw() = 0; // Pure virtual function (abstract method)
    virtual ~Shape() = default; // Virtual destructor for polymorphic deletion
};

class Circle : public Shape {
public:
    void draw() override {
        std::cout << "Drawing a circle\n";
    }
};

class Square : public Shape {
public:
    void draw() override {
        std::cout << "Drawing a square\n";
    }
};

int main() {
    // Shape shape; // Error: abstract classes cannot be instantiated.
    Shape* circle = new Circle();
    Shape* square = new Square();

    circle->draw(); // Drawing a circle
    square->draw(); // Drawing a square

    delete circle;
    delete square;

    return 0;
}
```

Circle and Square implement the draw contract defined by Shape. Deleting derived objects through a base pointer is appropriate only when the base has a virtual destructor (or another ownership mechanism that preserves the correct deletion operation). Prefer unique_ptr<Shape> for owning objects in modern C++.

## Practice

Add another shape without changing code consuming Shape. Test behavior through the interface. If no independent implementation or variation is needed, evaluate whether an extra abstraction brings real value.
