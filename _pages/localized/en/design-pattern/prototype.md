---
layout: single
lang: en
locale: en-US
title: "Prototype Pattern in C++: polymorphic cloning and ownership"
excerpt: "Create objects by cloning an existing prototype, choose copy semantics, and use RAII to manage ownership."
description: "Create objects by cloning an existing prototype, choose copy semantics, and use RAII to manage ownership."
permalink: /en/design-pattern/prototype/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-10-15
last_modified_at: 2027-01-01 23:08:00 +0900
---

## Prototype concept

The Prototype pattern creates a new object by copying a configured existing object instead of asking the client to construct a concrete class from scratch. It can simplify creation when setup is complex or the concrete type is selected at runtime. Cloning is not inherently faster than construction; measure actual setup and copy cost.

## Participants and operation

Prototype defines the cloning contract, commonly clone(). ConcretePrototype implements the operation for its concrete type. The client holds a prototype and calls clone() to obtain an independent object. Cloning must define shallow versus deep copying: what state is duplicated and what resources remain shared?

## Benefits and costs

Prototype encapsulates construction details, supports runtime types, and accommodates additional prototypes without changing generic clients. Complex resource ownership, graphs with cycles, and class hierarchies can make copying difficult. Avoid silently duplicating identity, open handles, or mutable shared state unless the contract permits it.

## C++ examples

```cpp
#include <iostream>
#include <string>
#include <memory>

class Shape { // Prototype interface
public:
    virtual ~Shape() {}
    virtual std::unique_ptr<Shape> clone() const = 0;
    virtual void draw() = 0;
};

class Rectangle : public Shape { // Concrete prototype
private:
    int width_;
    int height_;

public:
    Rectangle(int width, int height) : width_(width), height_(height) {}
    Rectangle(const Rectangle& other) : width_(other.width_), height_(other.height_) { // Copy constructor (value fields)
        std::cout << "Rectangle copy constructor called" << std::endl;
    }
    ~Rectangle(){
        std::cout << "Rectangle destructor called" << std::endl;
    }

    std::unique_ptr<Shape> clone() const override {
        return std::make_unique<Rectangle>(*this); // Clone by copying value fields
    }

    void draw() override {
        std::cout << "Drawing a rectangle with width " << width_ << " and height " << height_ << std::endl;
    }
};

class Circle : public Shape { // Another concrete prototype
private:
    int radius_;

public:
    Circle(int radius) : radius_(radius) {}
    Circle(const Circle& other) : radius_(other.radius_) { // Copy constructor (value fields)
        std::cout << "Circle copy constructor called" << std::endl;
    }
    ~Circle(){
        std::cout << "Circle destructor called" << std::endl;
    }
    std::unique_ptr<Shape> clone() const override {
        return std::make_unique<Circle>(*this); // Clone by copying value fields
    }

    void draw() override {
        std::cout << "Drawing a circle with radius " << radius_ << std::endl;
    }
};

int main() {
    auto rect = std::make_unique<Rectangle>(10, 20);
    auto rectClone = rect->clone();
    rectClone->draw(); // Drawing a rectangle with width 10 and height 20
    std::cout << std::endl;

    auto circle = std::make_unique<Circle>(5);
    auto circleClone = circle->clone();
    circleClone->draw(); // Drawing a circle with radius 5

    return 0;
}
```

The revised example returns unique_ptr<Shape> from clone() const, expressing independent ownership without manual deletion. Scalar fields naturally copy by value, so a deep-copy algorithm is unnecessary here. If the concrete type owns dynamically allocated data, implement the intended copy semantics explicitly.

## Practice

Compile with C++14+, clone each shape and verify the derived-type behavior. Change an original's mutable fields in an extended example and check that clones behave according to the contract. If sharing immutable large resources is intended, test that updates cannot inadvertently cross object boundaries.
