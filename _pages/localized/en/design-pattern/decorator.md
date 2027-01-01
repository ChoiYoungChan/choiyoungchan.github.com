---
layout: single
lang: en
locale: en-US
title: "Decorator Pattern in C++: compose behavior with wrappers"
excerpt: "Study Component and Decorator responsibilities, chaining, trade-offs and safe ownership."
description: "Study Component and Decorator responsibilities, chaining, trade-offs and safe ownership."
permalink: /en/design-pattern/decorator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-02-13
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Concept

Decorator is a structural pattern that adds behavior around a component without modifying its code. Multiple wrappers can be chained to form different combinations.

![UML diagram showing Component, ConcreteComponent, Decorator and ConcreteDecorator](https://user-images.githubusercontent.com/40765022/153752435-cadf59ac-f5d0-4a7e-848b-f9edf16daa7c.png)

*Source: [Wikipedia Decorator pattern](https://en.wikipedia.org/wiki/Decorator_pattern).*

## Participants

Component defines the contract. ConcreteComponent implements core behavior. Decorator implements the same interface and retains a wrapped component. ConcreteDecorator adds a capability, invoking the wrapped operation before or after its own work.

The client creates a base component, chooses decorators and passes the component into each wrapper. Chains preserve a common interface while changing behavior dynamically.

## Benefits and trade-offs

Decorator supports open/closed design, flexible runtime composition, reuse without subclass combinations and reduced duplication. Chains can create many small classes, complicate construction and make behavior ordering difficult to trace.

## C++ coffee example

```cpp
#include <iostream>
#include <string>
#include <memory>
#include <utility>

// Component interface
class Coffee {
public:
    virtual ~Coffee() {}
    virtual std::string getDescription() const = 0;
    virtual double getCost() const = 0;
};

// ConcreteComponent: Basic coffee
class SimpleCoffee : public Coffee {
public:
    std::string getDescription() const override {
        return "Simple Coffee";
    }
    double getCost() const override {
        return 1.0;
    }
};

// Decorator abstract class
class CoffeeDecorator : public Coffee {
protected:
    std::unique_ptr<Coffee> coffee;
public:
    explicit CoffeeDecorator(std::unique_ptr<Coffee> coffee) : coffee(std::move(coffee)) {}
    std::string getDescription() const override {
        return coffee->getDescription();
    }
    double getCost() const override {
        return coffee->getCost();
    }
};

// ConcreteDecorator: Add milk
class MilkDecorator : public CoffeeDecorator {
public:
    explicit MilkDecorator(std::unique_ptr<Coffee> coffee) : CoffeeDecorator(std::move(coffee)) {}
    std::string getDescription() const override {
        return CoffeeDecorator::getDescription() + ", Milk";
    }
    double getCost() const override {
        return CoffeeDecorator::getCost() + 0.5;
    }
};

// ConcreteDecorator: Add sugar
class SugarDecorator : public CoffeeDecorator {
public:
    explicit SugarDecorator(std::unique_ptr<Coffee> coffee) : CoffeeDecorator(std::move(coffee)) {}
    std::string getDescription() const override {
        return CoffeeDecorator::getDescription() + ", Sugar";
    }
    double getCost() const override {
        return CoffeeDecorator::getCost() + 0.2;
    }
};

int main() {
    auto coffee = std::make_unique<SimpleCoffee>();
    std::cout << coffee->getDescription() << " Cost: $" << coffee->getCost() << std::endl;

    auto milkCoffee = std::make_unique<MilkDecorator>(std::move(coffee));
    std::cout << milkCoffee->getDescription() << " Cost: $" << milkCoffee->getCost() << std::endl;

    auto milkSugarCoffee = std::make_unique<SugarDecorator>(std::move(milkCoffee));
    std::cout << milkSugarCoffee->getDescription() << " Cost: $" << milkSugarCoffee->getCost() << std::endl;


    return 0;
}
```

The revised implementation transfers ownership down the chain with unique_ptr; the outer wrapper destroys the chain automatically. It avoids dangling pointers and manual delete ordering. Each construction consumes the previous object. Compile with C++14+.

## Test and adapt

The expected costs are $1.0 for coffee, $1.5 for milk coffee and $1.7 after sugar. Test description and price independently, and test wrapper order for operations that are not commutative. Use integer minor currency units or Decimal-like types for real monetary contracts, not floating-point approximations.
