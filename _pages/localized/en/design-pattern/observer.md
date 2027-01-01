---
layout: single
lang: en
locale: en-US
title: "Observer Pattern in C++: notify subscribers of state changes"
excerpt: "Learn observer interfaces, subscription lifecycle, event notifications and safe usage constraints."
description: "Learn observer interfaces, subscription lifecycle, event notifications and safe usage constraints."
permalink: /en/design-pattern/observer/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-02-13
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Concept

Observer defines a one-to-many relationship. A Subject maintains a list of observers and notifies them when its state changes.

## Participants and flow

Subject manages subscriptions and notification. Observer defines the update operation. ConcreteSubject stores real state; ConcreteObserver implements reactions. Observers attach, the subject changes state, it notifies registered observers and each observer handles the update.

## Benefits and trade-offs

The subject need not know concrete observer types, so coupling is lower and new observers can be added without changing the subject. Observers can attach/detach at runtime. Frequent state changes can trigger needless work, and implicit notification paths are hard to debug.

## Applications

GUI clicks and text changes, model notifications to views, and live data alerts all use variants of this pattern.

## C++ example

```cpp
#include <iostream>
#include <vector>
#include <string>

// Observer interface
class Observer {
public:
    virtual ~Observer() {}
    virtual void update(const std::string& message) = 0;
};

// Subject interface
class Subject {
public:
    virtual ~Subject() {}
    virtual void attach(Observer* observer) = 0;
    virtual void detach(Observer* observer) = 0;
    virtual void notify() = 0;
};

// ConcreteSubject
class ConcreteSubject : public Subject {
private:
    std::vector<Observer*> observers;
    std::string message;

public:
    void attach(Observer* observer) override {
        observers.push_back(observer);
    }

    void detach(Observer* observer) override {
        for (auto it = observers.begin(); it != observers.end(); ++it) {
            if (*it == observer) {
                observers.erase(it);
                return;
            }
        }
    }

    void notify() override {
        for (Observer* observer : observers) {
            observer->update(message);
        }
    }

    void setMessage(const std::string& msg) {
        message = msg;
        notify(); // Notify observers on change
    }
};

// ConcreteObserver
class ConcreteObserver : public Observer {
private:
    std::string name;

public:
    ConcreteObserver(const std::string& n) : name(n) {}

    void update(const std::string& message) override {
        std::cout << name << " received message: " << message << std::endl;
    }
};

int main() {
    ConcreteSubject subject;
    ConcreteObserver observer1("Observer 1");
    ConcreteObserver observer2("Observer 2");

    subject.attach(&observer1);
    subject.attach(&observer2);

    subject.setMessage("Hello, observers!");
    subject.setMessage("Another message!");

    subject.detach(&observer1);

    subject.setMessage("Only observer 2 will receive this.");

    return 0;
}
```

The subject holds non-owning pointers. In this controlled example both observers outlive every notification; detach them before destruction in production. Do not mutate the subscription list during callbacks unless iteration safety is designed, and reject null and duplicate subscriptions if they are not part of the contract.

## Practice

The first two messages reach both observers; after detaching observer1 only observer2 receives the third. Add tests for no observers, duplicate attaches, exception in a callback and detaching. For concurrent notifications use synchronization and explicitly define callback ordering, or adopt established event facilities.
