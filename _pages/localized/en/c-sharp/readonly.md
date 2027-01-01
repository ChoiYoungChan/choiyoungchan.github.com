---
layout: single
lang: en
locale: en-US
title: "C# readonly and const: initialization, runtime values and immutable references"
excerpt: "Compare instance readonly, static readonly, structs and compile-time constants."
description: "Compare instance readonly, static readonly, structs and compile-time constants."
permalink: /en/c-sharp/readonly/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-04-05
last_modified_at: 2027-01-01
---

## What is readonly?
A readonly field can be assigned at declaration or in the containing type's constructor. Unlike const, the value may be computed at runtime. There is no requirement to explicitly assign it once; it can retain the default value, and assignments within the permitted constructor are allowed more than once. After construction the field cannot be reassigned.

## 1. Differences
| readonly | const |
|---|---|
| Runtime values, e.g. time or detected screen dimensions | Compile-time constant expression |
| Instance-specific, or explicitly static | Implicitly static for fields |
| Reference fields cannot be reassigned after construction | Restricted to types and values permitted by constant expressions |
| Commonly loaded from field | Constant may be embedded in consuming assemblies |

A runtime-initialized screen resolution is a good reason to use readonly instead of const. If public constants in a library change, dependent assemblies may need recompilation because the old value can be embedded.

## 2. Declaration, constructor, static and struct examples
```csharp
using System;

public class MyClass
{
    public readonly int Number = 10;
    public readonly string Text;
    public static readonly DateTime StartTime = DateTime.UtcNow;
    public const int MaxUsers = 100;

    public MyClass(string text) => Text = text;
}

public readonly struct Coordinates
{
    public readonly int X;
    public readonly int Y;

    public Coordinates(int x, int y) { X = x; Y = y; }
}

public class Circle
{
    public const double Pi = Math.PI;
    public double GetArea(double radius) => Pi * radius * radius;
}

// In Main:
// var item = new MyClass("Hello, world!");
// Console.WriteLine(item.Number); // 10
// Console.WriteLine(item.Text); // Hello, world!
// Console.WriteLine(MyClass.StartTime);
// Console.WriteLine(new Circle().GetArea(5)); // about 78.539816
```
The number initializes at declaration; Text is provided in the constructor. StartTime is initialized when the type initializes, not necessarily when the process starts. Coordinates is a readonly struct, and Circle uses a compile-time constant. The original area example with radius five returns approximately 78.54.

## 3. Readonly is not deep immutability
A readonly `List<int>` field prevents changing the reference but still allows Add on the referenced list. Use immutable collections or defensive copies when contents must remain immutable. Readonly struct members restrict mutation of their instance state, not arbitrary objects they reference.

## 4. Test
Attempt assignments outside construction to observe compile errors, check different constructor values across instances, and verify that public APIs cannot mutate intended immutable data. See [Unity const and readonly](https://choiyoungchan.github.io/unity%20code/unity-const-readonly/).
