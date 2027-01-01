---
layout: single
lang: en
locale: en-US
title: "C# record vs class: value equality and the shallow-copy trap of with"
excerpt: "Explore record equality, shallow with copies, mutable lists, and immutable model design."
description: "Explore record equality, shallow with copies, mutable lists, and immutable model design."
permalink: /en/c-sharp/csharp-record-equality-with-shallow-copy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:40:09 +0900
last_modified_at: 2027-01-01 14:03:55 +0900
---

## Comparing two objects holding the same values

An ordinary C# class uses reference identity unless custom equality is implemented. A data transfer object may instead need to compare the values it holds. C# record classes provide default value-based equality and the with expression.

```csharp
public record Product(string Sku, decimal Price);

var a = new Product("P-1", 100m);
var b = new Product("P-1", 100m);

if (a != b) throw new Exception("Expected value equality");
if (ReferenceEquals(a, b))
    throw new Exception("Distinct instances expected");

var discounted = a with { Price = 90m };
if (a.Price != 100m || discounted.Price != 90m)
    throw new Exception("Unexpected price");
```

This positional record generates init-only properties and represents the changed value as a new object. You can explicitly add settable properties to a record; record itself does not prohibit all mutation.

## 1. A with expression makes a shallow copy

```csharp
public record Basket(string Id, List<string> Items);

// Run in a separate method or top-level code
var original = new Basket("B-1", new List<string> { "A" });
var copy = original with { Id = "B-2" };

copy.Items.Add("B");
if (original.Items.Count != 2)
    throw new Exception("Expected shared list reference");
```

The default with copy is not a deep copy that recreates all objects referenced by reference-type fields. Use immutable collections or explicitly copy collections being changed when values must remain unchanged.

Members such as List<T> compare reference identity by default, so records may compare unequal even if two distinct lists contain identical elements. Implement a separate comparison policy if list-content equality is required.

## 2. Dictionary and Set keys

When using a record as a Dictionary key, be careful about changes to members involved in value hashing and equality. If the hash changes after inserting a key, lookup may fail. Model identifiers using immutable values where possible.

```csharp
public readonly record struct ProductKey(string SellerId, string Sku);
```

This value object can combine immutable string identifiers. The default value of a value type might not identify a valid product, so check for empty strings and similar invalid inputs at external boundaries.

## 3. Selection criteria

- Data snapshots and value objects: consider records.
- Entities with identity and lifecycle: classes with a domain-ID contract.
- Small immutable value types: consider readonly record struct.
- Complex comparisons involving multiple items: check the members' actual Equals contracts.

Convenient record syntax does not automatically define business invariants, database equality or serialization schema.

## 4. Testing

Test objects with identical fields, objects containing mutable references, whether the original is unchanged after with, and whether a newly constructed equal key can be found in a Dictionary. Place type declarations and executable example statements separately in appropriate test-project methods or top-level code.

## References

- [Microsoft Learn: Records (C#)](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/records)
- [Microsoft Learn: with expression](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/with-expression)
