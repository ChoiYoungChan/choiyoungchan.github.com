---
layout: single
lang: en
locale: en-US
title: "Hash maps: hashing, collisions and key-value lookup with C# Hashtable"
excerpt: "Understand hash functions, collision handling and the generic dictionary alternative."
description: "Understand hash functions, collision handling and the generic dictionary alternative."
permalink: /en/data-structure/hashmap/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-23
last_modified_at: 2027-01-01
---

## What is a hash map?
A hash map converts keys into hash codes and uses them to locate stored key-value pairs in a bucket structure. Equal keys must have equal hashes; unequal keys can collide. The map checks equality as well as the hash and resolves collisions through chaining, probing or another implementation-specific mechanism.

With a well-distributed hash and controlled load factor, lookup, insertion and deletion are average O(1), not universally worst-case constant. Unique keys can have duplicate values. Hashable keys must retain stable hash and equality behavior.

## 1. Dictionary versus hash map
![Original diagram comparing dictionary and hash map](https://github.com/user-attachments/assets/0f53f581-d572-4714-9673-4bb47cc47601)
A dictionary is a mapping abstraction and a hash map implements it using hashes. Generic `Dictionary<TKey,TValue>` is a hash-based map in .NET; Hashtable is an older non-generic API. See [dictionary structures](https://choiyoungchan.github.io/data%20structure/dictionary/).

## 2. C# example
```csharp
using System;
using System.Collections;
using System.Collections.Generic;

var legacy = new Hashtable();
legacy.Add("Alice", 30);
legacy.Add("Bob", 25);
legacy.Add("Charlie", 35);
Console.WriteLine(legacy["Alice"]); // 30
legacy["Alice"] = 31;
legacy.Remove("Charlie");
foreach (DictionaryEntry row in legacy)
    Console.WriteLine($"{row.Key}: {row.Value}");
Console.WriteLine(legacy.Count); // 2

var modern = new Dictionary<string, int> { ["Alice"] = 31, ["Bob"] = 25 };
if (modern.TryGetValue("Alice", out int age))
    Console.WriteLine(age);
```
The original Hashtable example stores people and ages, updates Alice to 31 and removes Charlie. Count is two. Generic Dictionary avoids casts and boxing of many value-type cases and is normally preferable in new code. Neither should be used for an externally promised sorted order.

## 3. Trade-offs and applications
Hash maps avoid linear search for identifiers, request fields, game inventory, word counts and in-memory record lookups. They consume bucket and metadata memory; collisions and table resizing can slow operations. A dense integer-key array may be more compact, and a sorted map is preferable when range queries or ordered iteration matter.

## 4. Verify
Test duplicate Add, replacement, deletion, absent keys and custom equality. Hash collisions do not imply equal objects. Use stable keys and let managed memory reclaim unreachable maps; monitor retained values and prevent unlimited growth. Measure lookup latency under realistic load levels before choosing a structure.
