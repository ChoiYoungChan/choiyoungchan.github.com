---
layout: single
lang: en
locale: en-US
title: "C# partial classes: split a type across source files"
excerpt: "Compile two files into a single type, with corrected Car property and initialization examples."
description: "Compile two files into a single type, with corrected Car property and initialization examples."
permalink: /en/c-sharp/partial_class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-11-27
last_modified_at: 2027-01-01
---

## What is a partial class?
Introduced in C# 2.0, partial allows a single logical class to be declared across multiple files. The compiler combines all parts. It is particularly useful for generated code (UI designers, source generators) and hand-written extensions where generated files must not be manually edited.

## 1. Pros and cons
Splitting a large type can reduce source-control conflicts and separate generated and manual code. It does not automatically enforce encapsulation or improve architecture: parts share private fields, and related methods hidden across many files hurt readability and debugging. Prefer independent types when responsibilities are genuinely separate.

## 2. Requirements
Each declaration uses partial and the same name, namespace and generic parameters; conflicting declarations are errors. It does not enable multiple base-class inheritance. Regular methods can return any valid type. Partial methods have separate language-version-specific rules; the historic optional partial void pattern is not a rule for all methods in a partial class.

## 3. Corrected three-file example
Create the three indicated files in one project (the snippets below are combined for presentation). The first holds private state and printing behavior, the second exposes properties, and the entry point assigns public property names rather than inaccessible fields.
```csharp
// Car01.cs
using System;
partial class Car
{
    private string _name = "";
    private int _year;

    public void DisplayCarInfo()
        => Console.WriteLine($"Name : {_name} Year : {_year}");
}

// Car02.cs (same namespace)
partial class Car
{
    public string Name { get => _name; set => _name = value; }
    public int Year { get => _year; set => _year = value; }
}

// Program.cs
class Example
{
    static void Main()
    {
        var car = new Car { Name = "Volvo_XC90", Year = 2022 };
        car.DisplayCarInfo();
    }
}
```
Expected output: Name : Volvo_XC90 Year : 2022.

## 4. Check your project
Build all parts together, verify one type appears in reflection, and test behavior through its public API. Keep namespaces and accessibility consistent. Do not use partial solely to conceal an oversized class that needs refactoring.
