---
layout: single
lang: en
locale: en-US
title: "C# implicit and explicit conversions: design predictable conversion operators"
excerpt: "Understand numeric conversion and safer custom unit and currency conversion design."
description: "Understand numeric conversion and safer custom unit and currency conversion design."
permalink: /en/c-sharp/implicit-explicit/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-02-16
last_modified_at: 2027-01-01
---

## Overview
C# implicit conversions need no cast expression. Explicit conversions require cast syntax and can lose precision or fail. User-defined conversion operators support domain types, but their behavior should match user expectations.
![Original comparison diagram of implicit and explicit conversions](https://github.com/user-attachments/assets/6f2016f7-63ee-4a3a-956d-a7b89c95b757)

## 1. Numeric and domain examples
```csharp
using System;
int x = 10;
double y = x; // implicit, exact for int values
double a = 9.7;
int b = (int)a; // explicit, truncates toward zero
Console.WriteLine($"{y}, {b}"); // 10, 9

Kilometer km = new(3);
Meter m = (Meter)km;
Console.WriteLine($"{m.Value} m"); // 3000 m

Dollar usd = new(10m);
Euro eur = usd.ConvertToEuro(0.9m);
Console.WriteLine($"{eur.Amount} EUR"); // 9.0 EUR, illustrative fixed rate

readonly record struct Kilometer(decimal Value)
{
    public static explicit operator Meter(Kilometer km)
        => new(checked(km.Value * 1000m));
}
readonly record struct Meter(decimal Value);

readonly record struct Dollar(decimal Amount)
{
    public Euro ConvertToEuro(decimal rate)
    {
        if (rate <= 0) throw new ArgumentOutOfRangeException(nameof(rate));
        return new Euro(Amount * rate);
    }
}
readonly record struct Euro(decimal Amount);
```
Every int is exactly representable as double, while the explicit double-to-int cast truncates toward zero. An implicit conversion is not universally lossless: converting long to float or double may round. Choose checked conversions for relevant overflow cases.

The original article illustrates dollars converted to euros at a fixed 0.9 example rate and kilometres converted to metres. The revised currency example makes the exchange rate an explicit input, not an implicit operator: real rates, rounding and conversion timestamps affect meaning. This rate is illustrative only, not a current quote. Decimal is used for money.

## 2. Custom conversion operators
```csharp
readonly record struct Count(int Value)
{
    public static implicit operator long(Count count) => count.Value;
}
// In a method:
// Count count = new(10);
// long value = count; // 10
```
The Count-to-long operator is implicit because it is a predictable widening representation. A declared explicit Kilometer-to-Meter conversion in the first example makes the unit change visible; unit conversion could also be a named method or safe implicit conversion if exact and within supported range. Data becoming numerically larger does not by itself require explicit conversion—the operator's declaration and failure semantics determine syntax.
![Original comparison diagram of implicit and explicit conversions](https://github.com/user-attachments/assets/1e95557b-f356-4a58-af64-23b7af7189e3)

## 3. Design and verification
Avoid surprising implicit operators, especially those doing I/O, using mutable global configuration, rounding, or throwing for ordinary inputs. Explicit casts are useful where a meaningful distinction or potential loss should be visible. Test zero, negative/invalid domain values, numeric extremes, overflow and round-trip accuracy. A named method often communicates complex conversion policies better than a cast.
