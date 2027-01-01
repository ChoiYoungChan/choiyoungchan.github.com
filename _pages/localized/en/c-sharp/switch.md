---
layout: single
lang: en
locale: en-US
title: "C# switch statements and expressions: pattern matching and fall-through"
excerpt: "Learn case labels, intentional goto case, type patterns, guards and exhaustive switch expressions."
description: "Learn case labels, intentional goto case, type patterns, guards and exhaustive switch expressions."
permalink: /en/c-sharp/switch/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-25
last_modified_at: 2027-01-01
---

## Branching with switch
A switch statement chooses a branch based on its expression. In C and C++, execution can continue into the next case if no break or other terminating transfer occurs. C# disallows implicit fall-through from a nonempty case; empty case labels may share a body, and goto case or goto default expresses an intentional transfer.

## 1. Statements, patterns and expressions
```csharp
using System;

int flag = 2;
switch (flag)
{
    case 1: Console.WriteLine("Function1"); break;
    case 2: Console.WriteLine("Function2"); break;
    default: Console.WriteLine("Function3"); break;
}

switch (1)
{
    case 1: Console.WriteLine("One"); goto case 2;
    case 2: Console.WriteLine("Two"); goto default;
    default: Console.WriteLine("Default"); break;
}

object data = 5;
switch (data)
{
    case "Test": Console.WriteLine("Test string"); break;
    case 3.14: Console.WriteLine("Specific double"); break;
    case DateTime dt: Console.WriteLine(dt); break;
    case int i when i > 10: Console.WriteLine($"{i} > 10"); break;
    case int i: Console.WriteLine($"{i} <= 10"); break;
    case string s: Console.WriteLine(s); break;
    case double d: Console.WriteLine(d); break;
    default: Console.WriteLine("No Match"); break;
}

static string GetDay(DayOfWeek day) => day switch
{
    DayOfWeek.Monday => "Monday",
    DayOfWeek.Tuesday => "Tuesday",
    DayOfWeek.Wednesday => "Wednesday",
    DayOfWeek.Thursday => "Thursday",
    DayOfWeek.Friday => "Friday",
    DayOfWeek.Saturday or DayOfWeek.Sunday => "Weekend",
    _ => throw new ArgumentOutOfRangeException(nameof(day))
};

Console.WriteLine(GetDay(DayOfWeek.Sunday)); // Weekend
```
The first switch prints Function2. The second prints One, Two, Default because transfers are explicit. In C++, a case 2 followed by case 3, case 4 and default without breaks could instead print 2, 3, 4, 5 through implicit fall-through; avoid accidental omissions of break.

## 2. C# pattern matching
Since C# 7, switch can match object types and capture variables, not just constants. A when guard refines a matching pattern. Specific patterns must precede broader ones; a later unreachable case causes a compile-time error. The sample checks a constant string and double, DateTime, and int with a guard. It prints 5 <= 10. Handle null deliberately if the domain includes it.

## 3. Switch expressions
C# 8 added switch expressions: the input precedes switch, arms use pattern => value, and _ handles unmatched input. C# 9 added or patterns such as the weekend grouping above. The fallback throws rather than misclassifying an undefined enum cast. If all seven individual weekday names are required, split Saturday and Sunday into individual arms. Expression-bodied methods use => as shown.

## 4. Verification
Test every case, default behavior and guard boundaries (10 and 11). Prefer switch expressions for concise mappings and statements for multi-step control flow.
