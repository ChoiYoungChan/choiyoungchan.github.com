---
layout: single
lang: en
locale: en-US
title: "Dynamic lists in C#: List<T>, capacity, insertion and removal"
excerpt: "Understand dynamic array costs and use List<T> for inventory-style records."
description: "Understand dynamic array costs and use List<T> for inventory-style records."
permalink: /en/data-structure/list/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-23
last_modified_at: 2027-01-01
---

## Overview
A list is an ordered sequence abstraction. C# `List<T>` specifically implements a dynamic array: contiguous internal slots, O(1) indexed access, and automatic expansion as entries are added. Count represents the actual number of items and Capacity is the allocated slot count. Clear and deletion do not normally shrink allocated capacity.

## 1. Strengths and limitations
Append is convenient and amortized O(1), although an individual expansion can allocate and copy O(n) entries. Insert or RemoveAt in the middle shifts later elements and is O(n); dynamic capacity does not eliminate movement. Finding an unsorted value takes O(n). Indexed retrieval is O(1).

For expected sizes, initialize Capacity or call EnsureCapacity to reduce repeated expansions. Excessive capacity wastes memory, and choosing a linked list solely for larger data is not automatically faster because lookup and locality differ.

## 2. C# examples
```csharp
using System;
using System.Collections.Generic;

var list = new List<int>(4);
list.Add(10); list.Add(20); list.Add(30);
list.Insert(1, 15); // 10,15,20,30
list.RemoveAt(2); // 10,15,30
bool removed = list.Remove(20); // False
int found = list.Find(x => x > 10); // 15
Console.WriteLine(found);
foreach (int number in list) Console.WriteLine(number);
Console.WriteLine(list.Count); // 3
list.Clear();

var items = new List<Item>
{
    new("Health Potion", 100), new("Elixir of Steel", 200)
};
Item? item = items.Find(i => i.Name == "Health Potion");
if (item is not null) items.Remove(item);
Console.WriteLine(items.Count); // 1

record Item(string Name, int Value);
```
The first example retains the original 10,20,30 sequence. RemoveAt(2) already removes 20 after insertion, so Remove(20) returns false. Find(x > 10) returns 15. Clear removes all items. The game example stores potions, searches by name, and checks for a missing result before removing it.

## 3. Uses and verification
Lists suit student/product sequences, game objects, web response collections and data analysis. Use arrays for fixed sizes, queues for FIFO, and dictionaries for frequent key lookup. Test empty lists, insertion at Count, invalid indices, duplicate values and a failed Find. A Find returning default can be ambiguous for values such as 0; FindIndex returns -1 when absent. Avoid modifying a List during foreach and document concurrency ownership.
