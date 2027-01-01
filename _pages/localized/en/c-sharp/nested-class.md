---
layout: single
lang: en
locale: en-US
title: "C# nested classes: group implementation details and control access"
excerpt: "Use public and private nested types and understand access to an outer object."
description: "Use public and private nested types and understand access to an outer object."
permalink: /en/c-sharp/nested-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-22
last_modified_at: 2027-01-01
---

## Overview
A nested class is defined inside another type. Nesting logically groups closely related types and limits their visibility. It is useful for helpers that only make sense inside an owning type, for example a private enumerator or formatter. It does not replace decomposition into separate services where responsibilities differ.

## 1. Declare and access nested types
```csharp
using System;

public class OuterClass
{
    private readonly string label = "Outer";

    public void ShowText()
        => Console.WriteLine("Test Inner Class by OuterClass");

    public class InnerClass
    {
        public void ShowText()
            => Console.WriteLine("Test Inner Class by InnerClass");
    }

    private sealed class Formatter
    {
        public string Format(OuterClass owner) => owner.label;
    }

    public string FormatLabel() => new Formatter().Format(this);
}

class Program
{
    static void Main()
    {
        var outer = new OuterClass();
        outer.ShowText();
        var inner = new OuterClass.InnerClass();
        inner.ShowText();
        Console.WriteLine(outer.FormatLabel());
    }
}
```
Expected output: Test Inner Class by OuterClass; Test Inner Class by InnerClass; Outer. The public nested type is accessed using OuterClass.InnerClass and does not require an outer instance for construction. The private Formatter cannot be instantiated directly outside OuterClass. Nested types can access the outer type's private members, but accessing an instance member still requires an explicit outer instance.

## 2. Access and maintainability
Public nested types are exposed as part of the API. Prefer private for pure implementation details, and add tests through the owning public methods. Nesting unrelated helpers damages discoverability and may introduce unnecessary dependencies. C# nested types differ from languages with implicit enclosing-instance references; do not assume there is an implicit this of the containing object. See [C++ nested classes](https://choiyoungchan.github.io/cpp/nested-class/) for related concepts.
