---
layout: single
lang: en
locale: en-US
title: "Nested classes in C++: scope, access and qualified names"
excerpt: "Group helpers inside classes and understand how public and private nested types differ."
description: "Group helpers inside classes and understand how public and private nested types differ."
permalink: /en/cpp/nested-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-22
last_modified_at: 2027-01-01
---

## What is a nested class?

A class declared within another class is called a nested class. Its name belongs to the enclosing class scope, allowing logically related types to stay together. A public nested type can be used from outside via a qualified name; a private nested type usually represents an implementation detail.

Related: [Nested classes in C#](https://choiyoungchan.github.io/c%20sharp/nested-class/).

## Working example

```cpp
#include <iostream>

class TestCpp {
public:
    class TestInnerClass {
    public:
        void ShowText() const { std::cout << "Inner Class test\n"; }
    };

    void ShowTextData() const { inner.ShowText(); }

private:
    TestInnerClass inner;
};

int main() {
    TestCpp outer;
    outer.ShowTextData();

    // TestInnerClass local; // Error: unqualified name
    TestCpp::TestInnerClass local;
    local.ShowText();
}
```

Within TestCpp the type name TestInnerClass can be used directly. In main, writing only TestInnerClass does not find the nested type with ordinary unqualified lookup. TestCpp::TestInnerClass works because the nested type is public. The example prints "Inner Class test" twice; the complete class declaration is included, repairing the fragment in the original source.

## Access and object lifetime

A nested class can access names available to the enclosing class under the normal access rules, including private members, but it does not implicitly have an instance of the enclosing object. To access its nonstatic members, receive a reference or pointer to an actual outer object. The enclosing class does not automatically gain special access to private nested members.

Use nested types for iterators, configuration structures and helper classes strongly tied to a parent API. Move independent types to namespace scope when they are broadly reused.
