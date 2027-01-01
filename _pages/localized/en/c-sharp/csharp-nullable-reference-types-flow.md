---
layout: single
lang: en
locale: en-US
title: "C# nullable reference types: flow analysis and explicit null contracts"
excerpt: "Use nullable declarations, NotNullWhen and boundary validation to avoid null dereferences."
description: "Use nullable declarations, NotNullWhen and boundary validation to avoid null dereferences."
permalink: /en/c-sharp/csharp-nullable-reference-types-flow/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01
---

## More null checks are not enough
An API may return no string, but callers cannot reliably remember every implied contract. Nullable reference types express nullability in type declarations and let the compiler track it with warnings. They do not introduce runtime non-null wrapper objects.

## 1. Specify the return contract
```csharp
#nullable enable
using System;
using System.Collections.Generic;
using System.Diagnostics.CodeAnalysis;

static class Program
{
    static bool TryGetName(Dictionary<int, string> data,
        int id, [NotNullWhen(true)] out string? name)
    {
        if (data.TryGetValue(id, out var value) &&
            !string.IsNullOrWhiteSpace(value))
        {
            name = value;
            return true;
        }
        name = null;
        return false;
    }

    static void Main()
    {
        var users = new Dictionary<int,string> { [1] = "Ada" };
        Console.WriteLine(TryGetName(users, 1, out var name)
            ? name.Length : 0);
        Console.WriteLine(TryGetName(users, 2, out var other)
            ? other.Length : 0);
    }
}
```
Run in a .NET console project; expected output is 3 then 0. NotNullWhen(true) promises the compiler the out value is not null when the method returns true. An implementation breaking this promise can still throw at runtime.

## 2. Compare ?, ?? and !
| Expression | Meaning |
|---|---|
| string? | Nullable reference intent |
| value?.Length | Null if value is null |
| value ?? "default" | Substitute a value only if null |
| value! | Suppress a static warning, without checking runtime value |

Using ! at every warning defeats the analysis. Validate real input at JSON, database and legacy API boundaries, then keep internal models non-null where possible.

## 3. Introduce nullable into existing projects
Enable Nullable in the project file, and fix DTO and service-return contracts before suppressions. Separate normal absence (user not found) from invalid state (mandatory configuration missing). Returning an empty string for both obscures failures. Configure nullable warnings as errors incrementally after addressing legacy code instead of making an entire project unbuildable.

## 4. Validate boundary cases
Test absent IDs, whitespace values and valid names. Test deserialized input with a missing mandatory field and reject it before accessing members. Compiler analysis complements runtime validation and unit tests; it does not replace them.

## References

- [Microsoft Learn: Nullable reference types](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/nullable-reference-types)
