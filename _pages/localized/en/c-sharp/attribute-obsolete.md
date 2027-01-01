---
layout: single
lang: en
locale: en-US
title: "C# ObsoleteAttribute: deprecate APIs without surprising consumers"
excerpt: "Use warnings or compile errors, supply migration alternatives and test compatibility."
description: "Use warnings or compile errors, supply migration alternatives and test compatibility."
permalink: /en/c-sharp/attribute-obsolete/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-05
last_modified_at: 2027-01-01
---

## Overview
ObsoleteAttribute marks members or types that should no longer be used. When source code refers to an obsolete API, the compiler emits a warning or error with an explanatory message. This communicates maintenance intent, guides future migrations and helps remove outdated code progressively. The attribute itself does not remove the method or guarantee binary compatibility.

## 1. Warning versus error
```csharp
using System;

public class Geometry
{
    [Obsolete("Use CalculateArea(double radius) instead.", false)]
    public double CalculateCircleArea(int radius)
        => CalculateArea(radius);

    public double CalculateArea(double radius)
    {
        if (radius < 0) throw new ArgumentOutOfRangeException(nameof(radius));
        return Math.PI * radius * radius;
    }

    [Obsolete("This legacy method was discontinued. Use CalculateArea.", true)]
    public double UnsafeLegacyArea(int radius)
        => CalculateArea(radius);
}

// In Main:
// var geometry = new Geometry();
// Console.WriteLine(geometry.CalculateCircleArea(5)); // Warning
// Console.WriteLine(geometry.CalculateArea(5)); // Normal
```
The second argument false emits a warning, while true makes ordinary source usage a compile-time error. The warning stage keeps the original method available while delegating to its replacement. For the radius 5 example both valid routes compute approximately 78.54. The error stage is appropriate after users have had a migration opportunity.

## 2. Deprecation lifecycle
Publish a replacement with clear parameters and behavior. Mark the old method with an actionable migration message; record the target version rather than silently changing it. Maintain compatibility for a planned transition period, then remove it in an explicit breaking release if necessary. Too many obsolete members can obscure the API, so track their removal.

## 3. Verify consumer experience
Compile a sample using each method and check the expected diagnostic. Test replacement behavior and old callers during transition, and review runtime/reflection usage separately. Setting true does not disable old binaries at runtime. Treat actual removal as a distinct compatibility change.
