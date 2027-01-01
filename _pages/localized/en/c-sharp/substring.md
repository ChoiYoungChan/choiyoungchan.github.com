---
layout: single
lang: en
locale: en-US
title: "C# Substring: boundaries, ranges and the Java difference"
excerpt: "Extract substrings safely; handle zero-length slices and avoid UTF-16 boundary mistakes."
description: "Extract substrings safely; handle zero-length slices and avoid UTF-16 boundary mistakes."
permalink: /en/c-sharp/substring/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01
---

## Overview
Substring returns a portion of an immutable string without modifying its original. Substring(startIndex) returns the suffix, while Substring(startIndex,length) returns exactly length UTF-16 code units. A result may require a new string allocation, except special cases such as an empty or unchanged substring.

## 1. Examples and corrected boundaries
```csharp
using System;
string text = "Hello, C# Programming!";
Console.WriteLine(text.Substring(7)); // C# Programming!
Console.WriteLine(text.Substring(0, 5)); // Hello
Console.WriteLine(text.Substring(7, 2)); // C#
Console.WriteLine(text.Substring(text.Length) == ""); // True
Console.WriteLine(text.Substring(text.Length, 0) == ""); // True

foreach (var (start, length) in new[]{(-1, 1), (7, 20)})
{
    try { Console.WriteLine(text.Substring(start, length)); }
    catch (ArgumentOutOfRangeException e) { Console.WriteLine(e.ParamName); }
}

ReadOnlySpan<char> part = text.AsSpan(7, 2);
Console.WriteLine(part.SequenceEqual("C#")); // True
Console.WriteLine(text[7..9]); // C#
```
A start index equal to Length is valid and returns an empty string (provided requested length is zero). A negative start or length, start beyond Length, or a length exceeding the remainder throws ArgumentOutOfRangeException. Avoid overflowing start+length when implementing separate validation: check length <= text.Length-start after validating start.

## 2. C# versus Java
Java substring(beginIndex,endIndex) uses an exclusive end index, not a length. The equivalent C# call is Substring(beginIndex,endIndex-beginIndex). Modern C# range syntax text[begin..end] also uses an exclusive end.

## 3. Practical uses
Substring can extract structured text, UI fields and fixed-format date/time strings; use appropriate parsers for dates and paths (Path.GetExtension, GetDirectoryName) instead of assuming separators or date layout. For hot parsing paths use AsSpan when an allocation-free view is adequate.

## 4. Unicode and tests
Indexing refers to UTF-16 code units, not user-perceived characters. Splitting a surrogate pair can produce invalid scalar text; consider Rune or StringInfo for Unicode-aware limits. Test empty ranges, exact endpoints, negative arguments, huge requested lengths and multilingual input.
