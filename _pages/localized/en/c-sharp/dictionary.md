---
layout: single
lang: en
locale: en-US
title: "C# Dictionary<TKey,TValue>: create, search and enumerate key/value data"
excerpt: "Learn Add, TryGetValue, Keys, Values and average lookup complexity in a complete example."
description: "Learn Add, TryGetValue, Keys, Values and average lookup complexity in a complete example."
permalink: /en/c-sharp/dictionary/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-10
last_modified_at: 2027-01-01
---

## What is a dictionary?
An associative array maps unique keys to values. A list accesses positions by integer index; a dictionary accesses entries by key, including IDs or strings. Duplicate values are allowed, duplicate keys are not. A dictionary is suitable for looking up domain items by identifiers rather than sequential positions.

## 1. Creation and initialization
Use explicit type `Dictionary<int,string>`, target-typed new(), or var with new `Dictionary<int,string>`(); a collection initializer supplies initial key-value pairs. Add throws on a duplicate key; assigning through the indexer adds or replaces an entry.

## 2. Insert, enumerate keys and values, search
```csharp
using System;
using System.Collections.Generic;

var animals = new Dictionary<int, string>
{
    { 1, "Dog" }, { 2, "Honey Badger" }
};
animals.Add(3, "Cat");

foreach (KeyValuePair<int, string> row in animals)
    Console.WriteLine($"[{row.Key} : {row.Value}]");
foreach (int key in animals.Keys)
    Console.WriteLine(key);
foreach (string value in animals.Values)
    Console.WriteLine(value);

Console.WriteLine(animals.ContainsKey(1)); // True
Console.WriteLine(animals.ContainsValue("Dog")); // True
if (animals.TryGetValue(1, out string? animal))
    Console.WriteLine(animal); // Dog

animals[3] = "Tiger"; // updates existing key
Console.WriteLine(animals.TryAdd(3, "Cat")); // False
```
The example retains the original three animals. Enumerating pairs exposes Key and Value, Keys returns the key collection and Values the values. ContainsKey checks key presence, ContainsValue searches values, and TryGetValue combines retrieval and presence safely without throwing if absent.

## 3. Performance and correctness
Typical key operations have average O(1) hash lookup, whereas ContainsValue scans entries in O(n). Do not rely on enumeration order as an ordering contract; sort explicitly for stable presentation. For case-insensitive strings, initialize with StringComparer.OrdinalIgnoreCase if that matches the application. Keys must remain stable under their hash/equality rules. A mutable key can become unreachable after its equality fields change.

## 4. Test boundaries
Verify missing keys, duplicate Add, replacement, deletion and duplicate values. Avoid ContainsKey followed by a lookup when TryGetValue suffices. A regular dictionary is not safe for concurrent mutation; use correct synchronization or a ConcurrentDictionary for appropriate operations.
