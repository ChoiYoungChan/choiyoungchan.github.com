---
layout: single
lang: en
locale: en-US
title: "Stacks: LIFO, push, pop and practical C# examples"
excerpt: "Understand stack operations, underflow and undo/redo or traversal applications."
description: "Understand stack operations, underflow and undo/redo or traversal applications."
permalink: /en/data-structure/stack/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-23
last_modified_at: 2027-01-01
---

## What is a stack?
A stack follows last-in, first-out (LIFO), like a pile of plates. Push adds an item to the top, pop removes the top item, and peek reads it without removal. Arbitrary middle access is not part of this abstraction.

## 1. Properties and trade-offs
Push and pop are O(1) for a fixed array or linked implementation and amortized O(1) for a growable array that occasionally resizes. Array-backed stacks have contiguous storage; linked stacks allocate nodes instead. Fixed-capacity stacks can overflow; popping empty causes underflow, while dynamic stacks grow within available memory.

## 2. C# example
```csharp
using System;
using System.Collections.Generic;

var stack = new Stack<int>();
stack.Push(10); stack.Push(20); stack.Push(30);
Console.WriteLine(stack.Peek()); // 30
Console.WriteLine(stack.Pop()); // 30
foreach (int value in stack) Console.WriteLine(value); // 20,10
Console.WriteLine(stack.Count); // 2
stack.Clear();
Console.WriteLine(stack.TryPop(out _)); // False

static bool Balanced(string input)
{
    var opened = new Stack<char>();
    foreach (char ch in input)
    {
        if (ch is '(' or '[' or '{') opened.Push(ch);
        else if (ch is ')' or ']' or '}')
        {
            if (!opened.TryPop(out char start)) return false;
            if ((start, ch) is not (('(', ')') or ('[', ']') or ('{', '}')))
                return false;
        }
    }
    return opened.Count == 0;
}
Console.WriteLine(Balanced("([{}])")); // True
Console.WriteLine(Balanced("([)]")); // False
```
.NET officially provides `Stack<T>` in System.Collections.Generic. The original values 10,20,30 give peek 30 and pop 30; enumeration visits 20,10. Peek and Pop throw on empty, while TryPeek and TryPop offer explicit success flags. Clear removes entries and releases references; buffers may retain capacity until disposal by GC or trimming.

The second example uses a stack to match nested delimiters, taking O(n) time and O(n) worst-case auxiliary space. Any mismatch or unmatched opener is rejected.

## 3. Applications
Function-call stacks track execution state and recursion. The abstract stack can also implement browser history, undo/redo (typically two stacks), depth-first search and restoring historical simulation states. Process call-stack exhaustion differs from an application container becoming full. Test empty, singleton, repeated pushes/pops, mismatched delimiters and deep nesting. Avoid unlimited retained undo history; define memory and count budgets.
