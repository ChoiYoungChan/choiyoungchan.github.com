---
layout: single
lang: en
locale: en-US
title: "C# is and as: safe reference conversions and interface pattern matching"
excerpt: "Distinguish type checks, nullable conversions, casts and interface-based dispatch."
description: "Distinguish type checks, nullable conversions, casts and interface-based dispatch."
permalink: /en/c-sharp/class-type-change/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-27
last_modified_at: 2027-01-01
---

## Overview
C# is tests runtime type compatibility; as performs a compatible conversion and returns null if it fails rather than throwing InvalidCastException. Neither allocates a new Dog or Cat in the reference-type example: a successful conversion is a different typed reference to the same object.

## 1. Type checks and conversions
```csharp
using System;

Animal myAnimal = new Dog();
Console.WriteLine(myAnimal is Dog); // True
Dog? myDog = myAnimal as Dog;
Cat? myCat = myAnimal as Cat;
Console.WriteLine(myDog is not null); // True
Console.WriteLine(myCat is null); // True

static void MakeSound(object? obj)
{
    if (obj is IAnimal animal)
        animal.Speak();
    else
        Console.WriteLine("Not an animal");
}
MakeSound(myDog); // Woof!
MakeSound("Not an animal");
MakeSound(null);

interface IAnimal { void Speak(); }
class Animal { }
class Dog : Animal, IAnimal
{
    public void Speak() => Console.WriteLine("Woof!");
}
class Cat : Animal { }
```
A plain is Dog expression returns bool. A declaration pattern such as obj is IAnimal animal checks and binds the typed variable simultaneously. as works for reference types and nullable value types, not ordinary nonnullable structs. A direct explicit cast can throw when incompatible.

## 2. Compare approaches
| Operator | Result on incompatibility | Use |
|---|---|---|
| is | false | Boolean check or declaration pattern |
| as | null | Optional conversion followed by null check |
| (T)cast | May throw | Known conversion contract or intentional failure |

![Original comparison diagram for is and as](https://github.com/user-attachments/assets/7d7d75ce-9677-41d4-82c1-a0b8d7b74af7)
The original comparison image illustrates the type-conversion choices. For routine polymorphism, prefer implementing a common interface and calling its methods instead of repeated downcasts. The example demonstrates a Dog implementing IAnimal, and safely distinguishes strings and null.

## 3. Test
Check a matching subclass, an incompatible subclass, null, and a boxed value where appropriate. A nullable variable returned by as must be checked before dereferencing. Do not mistake is/as for user-defined numeric conversion operators; they follow the supported runtime type conversion rules.
