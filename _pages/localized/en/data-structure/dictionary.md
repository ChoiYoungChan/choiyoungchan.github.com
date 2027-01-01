---
layout: single
lang: en
locale: en-US
title: "Dictionary data structures: key-value maps and practical lookup trade-offs"
excerpt: "Distinguish the map abstraction from hash implementation and use a C# dictionary."
description: "Distinguish the map abstraction from hash implementation and use a C# dictionary."
permalink: /en/data-structure/dictionary/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-23
last_modified_at: 2027-01-01
---

## What is a dictionary?
A dictionary (map or associative array) stores unique keys alongside their values. It specifies a lookup abstraction rather than a single physical representation. Hash tables implement it with average O(1) key operations; balanced trees give ordered traversal and O(log n) operations. Values may have arbitrary supported types, while keys must satisfy stable equality/hash requirements. For example Python list and dict values are allowed but those mutable types are generally not hashable keys.

## 1. Dictionary versus hash map
![Original diagram comparing dictionary and hash map](https://github.com/user-attachments/assets/558ce886-741b-447b-9df6-6b87152dacdd)
A hash map is one implementation of a dictionary. Python dict is hash-based and Python 3.7+ guarantees insertion order; an ordered tree map instead orders by its key comparator. C# Dictionary is hash-based but do not rely on its enumeration as a documented order contract. See [hash maps](https://choiyoungchan.github.io/data%20structure/hashmap/).

## 2. C# implementation example
```csharp
using System;
using System.Collections.Generic;

var ages = new Dictionary<string, int>
{
    ["Alice"] = 30,
    ["Bob"] = 25,
    ["Charlie"] = 35
};
Console.WriteLine(ages["Alice"]); // 30
Console.WriteLine(ages.ContainsKey("Bob")); // True
Console.WriteLine(ages.ContainsValue(25)); // True
ages["Alice"] = 31;
ages.Remove("Charlie");
foreach (var pair in ages)
    Console.WriteLine($"{pair.Key}: {pair.Value}");
Console.WriteLine(ages.Count); // 2
if (!ages.TryGetValue("Missing", out _))
    Console.WriteLine("Not found");
```
The example stores ages for Alice, Bob and Charlie, updates Alice and deletes Charlie. Count is two. Missing keys are handled explicitly. Adding a duplicate using Add throws; indexer assignment replaces the associated value.

## 3. Strengths and trade-offs
Key retrieval is generally faster than linear search and the API is convenient for structured records, web requests, game items, database row representations and word frequencies. Hash collisions and resizing affect time; hashing can consume more memory than a dense array. Libraries handle collisions internally, using techniques such as chaining or probing. The collision rate depends on hash distribution and load, not merely the domain size.

## 4. Verify
Test stable keys, deletion, duplicate keys and differing values. Use explicit ordering if presentation requires it. In managed languages release references when no longer needed; GC reclaims unreachable dictionary objects. Record lookup latency and footprint under realistic fill levels.
