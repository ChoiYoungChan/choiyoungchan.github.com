---
layout: single
lang: en
locale: en-US
title: "String length in C#: Length, iteration and Unicode text elements"
excerpt: "Reimplement string.Length for learning and distinguish UTF-16 code units from visible characters."
description: "Reimplement string.Length for learning and distinguish UTF-16 code units from visible characters."
permalink: /en/c-sharp/strlen-function/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-02-14
last_modified_at: 2027-01-01
---

## String length
Unlike C/C++ strlen, which searches for a null terminator in a C-style string, C# string.Length returns a stored count of UTF-16 code units. It is a read-only property and normally O(1). Embedded null characters are included rather than terminating the managed string.

## 1. Built-in property and educational implementation
```csharp
using System;
using System.Globalization;
using System.Linq;
using System.Text;

string str = "Hello, World!";
Console.WriteLine(str.Length); // 13

static int StringLength(string input)
{
    ArgumentNullException.ThrowIfNull(input);
    int length = 0;
    foreach (char ch in input) length++;
    return length;
}

Console.WriteLine($"Length of the string: {StringLength("sampleText")}"); // 10

string emoji = "A😀";
Console.WriteLine(emoji.Length); // 3 UTF-16 code units
Console.WriteLine(emoji.EnumerateRunes().Count()); // 2 Unicode scalar values
Console.WriteLine(StringInfo.ParseCombiningCharacters(emoji).Length); // 2 text elements
```
![Console output showing the length of sampleText](https://user-images.githubusercontent.com/40765022/232496467-c76a3cff-8274-40f5-b8cf-ad1a4928b81b.png)
The original sampleText example returns ten. The loop counts char values and matches Length, but costs O(n); use the built-in property in production.

## 2. Unicode is not the same as visible characters
The emoji example has two Unicode scalar values but three UTF-16 code units because the emoji is represented by a surrogate pair. StringInfo can count text elements, which may combine multiple scalars into one perceived character. For byte length use the intended encoding, for example Encoding.UTF8.GetByteCount(str). Do not use Length as a byte limit or truncate at arbitrary positions when the goal is user-visible characters.

## 3. Verification
Check empty input, ASCII, embedded U+0000, emoji and combined accent sequences. Define whether null should be rejected or treated as empty; the sample rejects null. Choose the metric appropriate to serialization, UI validation or storage limits.
