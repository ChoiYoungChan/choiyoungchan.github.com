---
layout: single
lang: en
locale: en-US
title: "C++ scope and name visibility: block, namespace, function and class"
excerpt: "Distinguish where identifiers can be used from object lifetime and linkage."
description: "Distinguish where identifiers can be used from object lifetime and linkage."
permalink: /en/cpp/scope/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-10-02
last_modified_at: 2027-01-01
---

## What does scope mean?

Scope describes where a name is visible in a program. It relates to, but is not the same as, storage duration, object lifetime or linkage. The original tutorial discusses five useful kinds.

### Block scope

Variables declared inside braces can normally be used from their declaration through the remainder of that block and nested blocks. An inner name may hide an outer one.

### File/global and namespace scope

A declaration outside a function or class is typically at namespace scope. A namespace-scope name with external linkage may refer to the same entity in another translation unit through an appropriate declaration. A namespace-level static name has internal linkage and is confined to its translation unit. Modern C++ also uses unnamed namespaces. Scope and linkage are separate concepts.

### Function scope

Labels are the classic function-scope example. A goto label can be referenced within the same function subject to jump restrictions; it is not visible outside that function. Ordinary function-local variables have block scope.

### Function prototype scope

Parameter names in a declaration can be omitted. Their declaration scope ends with the function declarator; use distinct names in a parameter list.

### Class scope

Members can be accessed according to class scope and access rules. Out-of-class member definitions use the qualified name Class::member. The :: prefix can select a global name explicitly when another name hides it.

## Sample code

```cpp
#include <iostream>

int number = 1;                   // namespace/global scope
int Function(int number);        // parameter name in declaration

class SampleClass {
    int m_number = 10;            // class scope
public:
    void Result();
};

void SampleClass::Result() {
    std::cout << m_number << ' ' << ::number
              << ' ' << Function(m_number) << '\n';
}

int Function(int number) { return number; }

int main() {
    int temp = 2;                 // block scope
    std::cout << number << ' ' << temp << '\n';
    {
        int local = 3;           // nested block scope
        std::cout << number << ' ' << temp << ' ' << local << '\n';
        goto done;
    }
done:                            // function-scope label
    SampleClass obj;
    obj.Result();
    std::cout << Function(5) << '\n';
}
```

Expected output:

    1 2
    1 2 3
    10 1 10
    5

The example fixes the original nonexistent global member and undefined function call, and uses standard int main. goto is shown only to demonstrate label scope; structured control flow is usually preferable. A block-scope static variable, for example, has restricted visibility but static storage duration, demonstrating why scope cannot be equated with lifetime.
