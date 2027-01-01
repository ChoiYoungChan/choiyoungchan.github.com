---
layout: single
lang: en
locale: en-US
title: "Factory Pattern in C++: Simple Factory, Factory Method and Abstract Factory"
excerpt: "Separate object construction from clients, compare factory variations and return owned products safely."
description: "Separate object construction from clients, compare factory variations and return owned products safely."
permalink: /en/design-pattern/factory/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-15
last_modified_at: 2027-01-01 23:08:00 +0900
---

## Object construction as a responsibility

Factory designs encapsulate object construction so client code depends on a product interface rather than hard-coding concrete creation logic. Factory Method specifically delegates which concrete product to create to subclasses.

## Variants

- Simple Factory: a function/class chooses a product using a condition or lookup.
- Factory Method: creator interface declares construction, and a subtype provides the concrete product.
- Abstract Factory: a contract creates families of compatible products.

## Benefits and costs

Construction can be reused, clients remain less coupled, and Factory Method or Abstract Factory may permit extensions without modifying their generic consumers. A Simple Factory often must be modified when adding types. Extra classes and dispatch can increase complexity; for simple construction a function may be enough.

## 1. Simple Factory in C++

```cpp
#include <iostream>
#include <string>
#include <memory>

class Product { // Product interface
public:
    virtual ~Product() {}
    virtual void use() = 0;
};

class ConcreteProductA : public Product { // Concrete product A
public:
    void use() override {
        std::cout << "Using ConcreteProductA" << std::endl;
    }
};

class ConcreteProductB : public Product { // Concrete product B
public:
    void use() override {
        std::cout << "Using ConcreteProductB" << std::endl;
    }
};

class SimpleFactory { // Simple factory
public:
    static std::unique_ptr<Product> createProduct(char type) {
        if (type == 'A') {
            return std::make_unique<ConcreteProductA>();
        } else if (type == 'B') {
            return std::make_unique<ConcreteProductB>();
        } else {
            return nullptr; // Invalid type
        }
    }
};

int main() {
    auto productA = SimpleFactory::createProduct('A');
    if (productA != nullptr) {
        productA->use(); // Using ConcreteProductA
    }

    auto productB = SimpleFactory::createProduct('B');
    if (productB != nullptr) {
        productB->use(); // Using ConcreteProductB
    }

    auto productC = SimpleFactory::createProduct('C'); // Invalid type
    if (productC == nullptr){
        std::cout << "Invalid product type" << std::endl;
    }

    return 0;
}
```

An invalid type returns nullptr; callers check before invoking the product. unique_ptr expresses ownership and releases products automatically.

## 2. Factory Method in C++

```cpp
#include <iostream>
#include <string>
#include <memory>

class Product { // Product interface
public:
    virtual ~Product() {}
    virtual void use() = 0;
};

class ConcreteProductA : public Product { // Concrete product A
public:
    void use() override {
        std::cout << "Using ConcreteProductA" << std::endl;
    }
};

class ConcreteProductB : public Product { // Concrete product B
public:
    void use() override {
        std::cout << "Using ConcreteProductB" << std::endl;
    }
};

class Creator { // Creator interface
public:
    virtual ~Creator() {}
    virtual std::unique_ptr<Product> createProduct() = 0;
    void someOperation() {
        auto product = this->createProduct();
        product->use();
    }
};

class ConcreteCreatorA : public Creator { // Concrete creator A
public:
    std::unique_ptr<Product> createProduct() override {
        return std::make_unique<ConcreteProductA>();
    }
};

class ConcreteCreatorB : public Creator { // Concrete creator B
public:
    std::unique_ptr<Product> createProduct() override {
        return std::make_unique<ConcreteProductB>();
    }
};

int main() {
    auto creatorA = std::make_unique<ConcreteCreatorA>();
    creatorA->someOperation(); // Using ConcreteProductA

    auto creatorB = std::make_unique<ConcreteCreatorB>();
    creatorB->someOperation(); // Using ConcreteProductB

    return 0;
}
```

The creator's generic someOperation() delegates creation to its concrete subtype and uses the product interface.

## 3. Abstract Factory and selection

When a GUI needs several products from one family (window, button and menu), Abstract Factory can construct compatible sets and keep family-specific choices in one place. Factory Method is enough when only one product creation varies; Simple Factory is appropriate for a small fixed set.

## Practice

Compile each example separately with C++14+. Test type A, B and invalid C for Simple Factory. Add a new concrete creator and verify generic someOperation() needs no modification. Document whether factory calls may fail and who owns the returned object.
