---
layout: single
lang: en
locale: en-US
title: "C# bitwise operators: masks, flags, shifts and compact binary state"
excerpt: "Apply AND, OR, XOR, NOT and shifts while accounting for signed integers and permission flags."
description: "Apply AND, OR, XOR, NOT and shifts while accounting for signed integers and permission flags."
permalink: /en/c-sharp/bitwise-operator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-02-20
last_modified_at: 2027-01-01
---

## Overview
Bitwise operations manipulate binary representations. They are useful in fixed-width protocol fields, flags, embedded programming and compact in-memory state. Binary masking can encode several booleans into one byte, though application-level memory savings depend on actual representation.

## 1. Operators
| Operator | Meaning |
|---|---|
| & | AND: both bits are 1 |
| OR (vertical bar) | Either bit is 1 |
| ^ | XOR: bits differ |
| ~ | Complement each bit |
| << | Left shift |
| >> | Right shift |

## 2. Masks, permission flags and compact data
```csharp
using System;
int mask = 0b00000100; // third bit, zero-based index 2
int value = 0b00001010;
Console.WriteLine((value & mask) != 0); // False
value |= mask; // 0b00001110
value &= ~mask; // 0b00001010
value ^= mask; // toggle bit -> 0b00001110

Permissions permissions = Permissions.Read | Permissions.Write;
Console.WriteLine((permissions & Permissions.Read) != 0); // True
permissions |= Permissions.Execute;
permissions &= ~Permissions.Write;
Console.WriteLine(permissions); // Read, Execute

int n = 10;
Console.WriteLine(n << 1); // 20
Console.WriteLine(n >> 1); // 5

byte packed = 0;
packed |= 1 << 0;
packed |= 1 << 7;
Console.WriteLine(Convert.ToString(packed, 2)); // 10000001

[Flags]
enum Permissions { None=0, Read=1, Write=2, Execute=4, Delete=8 }
```
The original mask 0b00000100 checks bit index 2 of 0b00001010: it is false before setting. OR sets, AND with complement clears, XOR toggles. Each permission is a distinct power of two. To check a combination of all required flags, compare (flags & required) == required rather than only != 0.

## 3. Shifts and performance
For positive integers, shifting left by one doubles within the representable range and shifting right by one divides by two rounding down. Signed right shifts propagate the sign bit; -3 >> 1 is -2, while -3 / 2 is -1. Unsigned right shifts differ. Left shifts discard high bits and are not automatically checked for overflow; use arithmetic when overflow or exact rounding matters. Modern compilers often optimize multiplication/division by powers of two, so prefer clear semantics and profile before manual replacement.

## 4. Verification
Test zero, maximum-width values, negative signed values and each flag operation. AND, OR and XOR also work on bool with non-short-circuit evaluation. Use a valid-bit mask to reject unknown permission bits from external input, and specify the binary byte ordering in network/file formats.
