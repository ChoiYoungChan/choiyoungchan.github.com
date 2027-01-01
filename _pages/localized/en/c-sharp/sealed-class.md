---
layout: single
lang: en
locale: en-US
title: "C# sealed classes and sealed overrides: control inheritance"
excerpt: "Prevent derived classes or further overriding while preserving normal polymorphic use."
description: "Prevent derived classes or further overriding while preserving normal polymorphic use."
permalink: /en/c-sharp/sealed-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-01-10
last_modified_at: 2027-01-01
---

## What does sealed mean?
A sealed class is a terminal type in its inheritance hierarchy: instances may be created but no other class can derive from it. An abstract class cannot be instantiated directly and may contain abstract and concrete members. A sealed class cannot declare new virtual or abstract members, but it can inherit or override virtual members from a base class.

## 1. Seal a class or an override
```csharp
using System;

sealed class Rectangle
{
    private readonly int length;
    private readonly int width;
    public Rectangle(int l, int w)
    {
        if (l < 0 || w < 0) throw new ArgumentOutOfRangeException();
        length = l;
        width = w;
    }
    public int GetArea() => checked(length * width);
}

class Base
{
    public virtual string Describe() => "Base";
}
class Middle : Base
{
    public sealed override string Describe() => "Middle";
}
class Final : Middle { }

// In Main:
// Console.WriteLine(new Rectangle(4, 5).GetArea()); // 20
// Base item = new Final(); Console.WriteLine(item.Describe()); // Middle
```
Rectangle prevents subclassing while providing normal methods. The dimension validation and checked multiplication prevent negative values or silent integer overflow. The original 4×5 example returns 20. Middle is not sealed as a class; only Describe's override is sealed. Final may inherit Middle, but cannot override Describe again. A property override may similarly be sealed. The sealed modifier on a method or property must accompany override, not an ordinary nonvirtual declaration.

## 2. Design and verification
Seal classes to clarify invariants or extension boundaries, not just because inheritance is unused today. Prefer composition or interfaces if behavior needs substitution. Verify that the comments' Main expressions print 20 and Middle, and that attempts to derive from Rectangle or override the sealed method fail compilation. Treat potential dispatch optimization as implementation-dependent rather than the principal reason to seal.
