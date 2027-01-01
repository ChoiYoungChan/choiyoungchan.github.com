---
layout: single
lang: en
locale: en-US
title: "C# enums: named constants, switch expressions and flags"
excerpt: "Represent states and options using enums, validate underlying values and combine flags."
description: "Represent states and options using enums, validate underlying values and combine flags."
permalink: /en/c-sharp/enum/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-10-05
last_modified_at: 2027-01-01
---

## Overview
An enum is a named set of integral constants: weekdays, colors, game state, connection status or error codes can be easier to understand than magic numbers. The default underlying type is int; values begin at zero and increment unless explicitly assigned, and other integral underlying types can be declared. Members support type-safe comparison and meaningful naming.

## 1. State, switch and method parameters
```csharp
using System;

var today = Day.Wednesday;
if (today == Day.Sunday || today == Day.Saturday)
    Console.WriteLine("Weekend");

static string Describe(Color color) => color switch
{
    Color.Red => "Red",
    Color.Green => "Green",
    Color.Blue => "Blue",
    _ => "Unknown color"
};

static string DrawShape(Shape shape) => shape switch
{
    Shape.Circle => "Draw circle",
    Shape.Rectangle => "Draw rectangle",
    Shape.Triangle => "Draw triangle",
    _ => "Unknown shape"
};

Console.WriteLine(Describe(Color.Green)); // Green
Console.WriteLine(DrawShape(Shape.Circle)); // Draw circle

enum Day { Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday }
enum Color { Red, Green, Blue }
enum Shape { Circle, Rectangle, Triangle }
```
Unlike strings, enum parameters document the intended domain and make misspelled names compile-time errors. The default switch arm is important: casts from integers can create values without named members. Validate untrusted values with Enum.IsDefined when the enum is not a flag set. Do not assume declaring an enum prevents arbitrary underlying values at runtime.

## 2. Combine independent options
```csharp
[Flags]
enum Permission
{
    None = 0,
    Read = 1,
    Write = 2,
    Execute = 4
}

// In a method:
Permission access = Permission.Read | Permission.Write;
bool canWrite = (access & Permission.Write) == Permission.Write;
```
Each nonzero permission uses exactly one bit, allowing bitwise OR to combine them and bitwise AND to test them. Use a zero None member. For flags, validate permitted bits with a mask rather than requiring the exact combined numeric value to be named.

## 3. Maintainability
Enums communicate state, support options and error categorization. Prefer descriptive names. Explicit numbers are recommended for serialized formats; do not reorder existing members if consumers persist numeric values. Test defined values and an unknown integer cast. An enum with only mutually exclusive states should not use Flags.
