---
layout: single
lang: en
locale: en-US
title: "C++ constructors and destructors: initialization and cleanup"
excerpt: "Understand default, overloaded and default-argument constructors, plus destructor order."
description: "Understand default, overloaded and default-argument constructors, plus destructor order."
permalink: /en/cpp/constructor_destructor/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-13
last_modified_at: 2027-01-01
---

## Constructor and destructor

A constructor is a special member function used when an object is constructed to initialize its state. Its name matches the class name and it has no return type (not even void). A destructor runs at the end of an object's lifetime and is named ~ClassName. It takes no ordinary arguments and has no return type. A destructor is not an automatic garbage collector; ownership of raw resources must still be designed.

## Construction forms

A default constructor can be called with no arguments. An overloaded parameterized constructor can coexist with a default constructor when their signatures avoid ambiguity. For example, TestCpp() and TestCpp(std::string,int) are distinct. A constructor whose parameters all have defaults may itself serve as the default constructor. Do not add an additional zero-argument overload that would make default construction ambiguous.

Prefer a member initializer list to assignment in the constructor body, particularly for const, reference and non-default-constructible members. Initialization order follows member declaration order, not the order written in the list.

## Complete example with default arguments

```cpp
#include <iostream>
#include <string>
#include <utility>

class TestCpp {
public:
    TestCpp(std::string name = "TestCpp", int age = 22)
        : m_name(std::move(name)), m_age(age) {}
    ~TestCpp() {
        std::cout << "Destroy " << m_name << " : " << m_age << '\n';
    }
    void ShowInfo() const {
        std::cout << m_name << " : " << m_age << '\n';
    }
private:
    std::string m_name;
    int m_age;
};

int main() {
    TestCpp a;
    TestCpp b("Constructor");
    TestCpp c("Constructor", 23);
    a.ShowInfo();
    b.ShowInfo();
    c.ShowInfo();
}
```

Expected information rows: TestCpp : 22, Constructor : 22, Constructor : 23. Destruction occurs on scope exit in reverse construction order: c, b, a. The original example repeatedly declared the same local variable and assigned NULL to an int in cleanup; those issues are corrected. std::string already manages its own memory, so assigning an empty string in a destructor is unnecessary.

Prefer Rule of Zero where standard members already own resources. Use a virtual base destructor when deleting derived instances through the base pointer is intended. A destructor should not throw; if construction throws, already-constructed subobjects are destroyed, but an object that never completed construction does not have its destructor run.
