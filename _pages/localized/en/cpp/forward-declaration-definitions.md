---
layout: single
lang: en
locale: en-US
title: "Forward declarations and definitions in C++: visibility, prototypes and linkage"
excerpt: "Resolve declaration-order errors and distinguish declarations from definitions."
description: "Resolve declaration-order errors and distinguish declarations from definitions."
permalink: /en/cpp/forward-declaration-definitions/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-01-02
last_modified_at: 2027-01-01
---

## Why does the compiler not find Add?

Consider main calling Add(1,2) while Add is defined later and no prior declaration exists. Even though the whole source file contains the function body, ordinary name lookup at the call site cannot find it. Visual C++ may report C3861, identifier not found. Moving the function definition before main solves the simple example, but relying on physical definition order is impractical in large programs.

## Forward declaration

A forward declaration informs the compiler about an identifier before its definition. For functions, a prototype describes the return type, name and parameter types, ending with a semicolon and no body. Parameter names are optional, but meaningful names help collaborators understand the intended arguments.

```cpp
#include <iostream>

int Add(int x, int y); // Declaration

int main() {
    std::cout << "The sum of 1 and 2 is: " << Add(1, 2) << '\n';
}

int Add(int x, int y) { // Definition
    return x + y;
}
```

Expected output:

    The sum of 1 and 2 is: 3

## Declaration versus definition

The original text accidentally reversed the concepts. A declaration introduces an entity's name and type. A definition also provides the function body or defines storage for an object.

| Code | Meaning |
| --- | --- |
| int Add(int, int); | Function declaration only |
| int Add(int x,int y) { return x+y; } | Function definition |
| extern int game_money; | Variable declaration without defining storage |
| int game_money = 0; | Variable definition |

Every definition is a declaration, but not every declaration defines an entity. Put reusable declarations in headers, include the header in callers and in the implementation file, and provide the matching definition in a source file. A missing definition can compile but fail at link time. Avoid multiple non-inline external definitions across translation units.

Class forward declarations, such as class Engine;, also allow some pointer/reference declarations without the complete type. Constructing an Engine by value or accessing its members needs the complete definition.
