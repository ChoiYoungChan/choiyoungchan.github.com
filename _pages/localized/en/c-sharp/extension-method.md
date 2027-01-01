---
layout: single
lang: en
locale: en-US
title: "C# extension methods: add reusable behavior without changing a class"
excerpt: "Define a static extension method, invoke it correctly and handle null and culture deliberately."
description: "Define a static extension method, invoke it correctly and handle null and culture deliberately."
permalink: /en/c-sharp/extension-method/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-01-15
last_modified_at: 2027-01-01
---

## Overview
An extension method adds callable behavior to an existing type without modifying its source. Like an accessory attached to a phone, it extends how a type is used without opening its implementation. The familiar declaration form uses a static method in a non-generic static class, with this on the first parameter. LINQ extensively employs this mechanism.

## 1. Uppercase the first letter
```csharp
using System;

public static class StringExtension
{
    public static string? MakeFirstLetterUpperCase(this string? input)
    {
        if (string.IsNullOrEmpty(input)) return input;
        return char.ToUpperInvariant(input[0]) + input.Substring(1);
    }
}

public class Program
{
    public static void Main()
    {
        string input = "hello, world!";
        Console.WriteLine(input.MakeFirstLetterUpperCase());
        Console.WriteLine(StringExtension.MakeFirstLetterUpperCase(input));
    }
}
```
Both calls print Hello, world! The first uses instance-style syntax; the second invokes the static method directly, which is legal when the argument list matches. Extension methods do not change a type's actual instance members and cannot access its private state.

## 2. Important boundaries
An applicable existing instance method takes precedence over extension methods. Import the extension's namespace to make it available. This example deliberately uses invariant casing for deterministic behavior and returns null or empty unchanged, so its return type is nullable. char operates on a UTF-16 code unit; complex Unicode text, locale-sensitive casing and grapheme clusters may require a text-element-aware approach.

## 3. Test and maintain
Check normal text, already-capitalized text, empty and null. Keep extensions small, well-named and cohesive. When you own the original type, a regular instance method may offer clearer discoverability; do not hide major business rules in broad extension namespaces.
