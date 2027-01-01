---
layout: single
lang: en
locale: en-US
title: "C# properties: accessors, validation and automatic properties"
excerpt: "Encapsulate fields, validate assignments and expose computed read-only properties."
description: "Encapsulate fields, validate assignments and expose computed read-only properties."
permalink: /en/c-sharp/property/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01
---

## What is a property?
A C# property exposes a member with field-like syntax while using accessor logic. It supports validation, computed values and encapsulation in classes, structs and interfaces. get runs when reading; set runs when writing and receives the implicit parameter value. A read-only property uses only get; write-only properties are possible but rare because they can surprise callers.

## 1. Define accessors
The typical declaration has accessibility, type, name and accessors; public property names use PascalCase. Keep backing fields private to preserve invariants. The following example validates a person's name and age and exposes a computed introduction. It throws clear exceptions rather than just logging invalid input.
```csharp
using System;

public class Person
{
    private string name = "Unknown";
    private int age;

    public string Name
    {
        get => name;
        set
        {
            if (string.IsNullOrWhiteSpace(value))
                throw new ArgumentException("Name cannot be empty.", nameof(value));
            name = value;
        }
    }

    public int Age
    {
        get => age;
        set
        {
            if (value < 0) throw new ArgumentOutOfRangeException(nameof(value));
            age = value;
        }
    }

    public string Introduction => $"My name is {Name}, and I am {Age}.";
    public string Id { get; init; } = Guid.NewGuid().ToString();
}

public class Program
{
    static void Main()
    {
        var person = new Person { Name = "Hong Gil-dong", Age = 30 };
        Console.WriteLine(person.Name);
        Console.WriteLine(person.Age);
        Console.WriteLine(person.Introduction);
        try { person.Name = ""; } catch (ArgumentException e) { Console.WriteLine(e.Message); }
        try { person.Age = -5; } catch (ArgumentException e) { Console.WriteLine(e.Message); }
    }
}
```
The valid object prints Hong Gil-dong, 30, and the introduction. Invalid writes do not change the previous valid state.

## 2. Automatic properties
C# 3 introduced properties like public string Name { get; set; }. The compiler supplies the backing field and accessors. They suit simple values without custom logic. Use private set to restrict updates, or init to allow assignment only during construction/object initialization. The example uses init for Id.

## 3. Properties versus methods
Properties should behave like lightweight values, with predictable access and preferably no costly side effects. Methods better express operations involving I/O, expensive computation or state changes. UI frameworks such as WPF and WinForms use properties for data binding; change notification may require INotifyPropertyChanged. An auto-property does not provide notification by itself.

## 4. Verify
Test valid and invalid assignments, getters, computed introduction, and attempted changes to init-only members. For domain constraints that must hold at creation, consider validated constructors rather than relying on later property assignment.
