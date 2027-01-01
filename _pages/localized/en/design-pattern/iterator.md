---
layout: single
lang: en
locale: en-US
title: "Iterator Pattern in C++: traverse a collection without exposing its representation"
excerpt: "Understand collection traversal, iterator interfaces, memory ownership and exhaustion handling."
description: "Understand collection traversal, iterator interfaces, memory ownership and exhaustion handling."
permalink: /en/design-pattern/iterator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-29
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Concept

An iterator allows sequential access to a collection without exposing its storage. C++ standard iterators for vector, map and list are familiar examples. Arrays also support iterator traversal; linked lists especially illustrate why a uniform iterator interface is useful.

## Reasons and constraints

This can improve collection cohesion, simplify client traversal, and preserve encapsulation. However, exposing mutable internals or allowing invalidated iterators can undermine it. Dynamically allocated iterators require a clear owner.

## Structure

![UML showing iterator and aggregate interfaces with concrete implementations](https://user-images.githubusercontent.com/40765022/153753719-ec44a107-2196-4cca-88a9-d7b71f16fd5d.jpg)

*Source: [Wikipedia Iterator pattern](https://ko.wikipedia.org/wiki/%EB%B0%98%EB%B3%B5%EC%9E%90_%ED%8C%A8%ED%84%B4).*

The aggregate provides an iterator; the iterator stores traversal state and implements first, next, current and done operations. The sample owns a snapshot of the vector, not a live view.

## C++ example

```cpp
#include <iostream>
#include <vector>
#include <memory>
#include <stdexcept>

// Iterator interface
class Iterator{
public:
    virtual ~Iterator() {}
    virtual void First() = 0;
    virtual void Next() = 0;
    virtual bool IsDone() const = 0;
    virtual int CurrentItem() const = 0;
};

// Concrete Iterator class
class ConcreteIterator : public Iterator {
private:
    std::vector<int> collection_;
    std::size_t current_index_ = 0;

public:
    ConcreteIterator(const std::vector<int>& collection) : collection_(collection) {}

    void First() override {
        current_index_ = 0;
    }

    void Next() override {
        current_index_++;
    }

    bool IsDone() const override {
        return current_index_ >= collection_.size();
    }

    int CurrentItem() const override {
        if (IsDone()) {
            throw std::out_of_range("iterator exhausted");
        }
        return collection_[current_index_];
    }
};

// Aggregate interface
class Aggregate {
public:
    virtual ~Aggregate() {}
    virtual std::unique_ptr<Iterator> CreateIterator() = 0;
};

// Concrete Aggregate class
class ConcreteAggregate : public Aggregate {
private:
    std::vector<int> collection_;

public:
    ConcreteAggregate(const std::vector<int>& collection) : collection_(collection) {}

    std::unique_ptr<Iterator> CreateIterator() override {
        return std::make_unique<ConcreteIterator>(collection_);
    }
};

int main() {
    std::vector<int> numbers = {1, 2, 3, 4, 5};
    ConcreteAggregate aggregate(numbers);
    auto iterator = aggregate.CreateIterator();

    for (iterator->First(); !iterator->IsDone(); iterator->Next()) {
        std::cout << iterator->CurrentItem() << " ";
    }
    std::cout << std::endl;


    return 0;
}
```

The improved example uses unique_ptr for automatic cleanup and throws if CurrentItem is requested at exhaustion instead of returning -1, which could be a legitimate collection value. Compile with C++14 or later.

## Practice

Test an empty collection, advance until done, and confirm the exception when reading beyond the end. Real standard container iterators often reference live storage; insert/erase operations have different invalidation rules. Choose snapshot traversal only when copying the data is acceptable.
