---
layout: single
lang: en
locale: en-US
title: "Linked lists: singly, doubly and circular structures in C#"
excerpt: "Implement node linking, removal and correct empty-list behavior; compare built-in LinkedList."
description: "Implement node linking, removal and correct empty-list behavior; compare built-in LinkedList."
permalink: /en/data-structure/linked-list/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-23
last_modified_at: 2027-01-01
---

## Overview
Linked lists store nodes connected by references. A singly linked node holds data and its next reference; a doubly linked node adds a previous reference; a circular list connects the last node back to the first. The technique underlies many tree, graph and cache structures, but arrays usually provide faster indexing and better cache locality.

## 1. Trade-offs
Insertion or removal can be O(1) when the necessary node and its predecessor (if needed) are already known. Searching by value or index takes O(n). Each node adds reference and allocation overhead. Updating links incorrectly can lose a sublist. Keep head, tail and endpoint invariants explicit.

## 2. Singly linked list
```csharp
using System;

sealed class SinglyList
{
    private sealed class Node
    {
        public int Value;
        public Node? Next;
        public Node(int value) => Value = value;
    }
    private Node? head;
    public void AddFirst(int value) => head = new Node(value) { Next = head };
    public void AddLast(int value)
    {
        var node = new Node(value);
        if (head is null) { head = node; return; }
        var p = head;
        while (p.Next is not null) p = p.Next;
        p.Next = node;
    }
    public bool AddAfter(int existing, int value)
    {
        for (var p = head; p is not null; p = p.Next)
        {
            if (p.Value != existing) continue;
            p.Next = new Node(value) { Next = p.Next };
            return true;
        }
        return false;
    }
    public bool Remove(int value)
    {
        Node? prev = null;
        for (var p = head; p is not null; p = p.Next)
        {
            if (p.Value == value)
            {
                if (prev is null) head = p.Next;
                else prev.Next = p.Next;
                return true;
            }
            prev = p;
        }
        return false;
    }
    public int GetAt(int index)
    {
        if (index < 0) throw new ArgumentOutOfRangeException(nameof(index));
        var p = head;
        while (index-- > 0 && p is not null) p = p.Next;
        return p?.Value ?? throw new ArgumentOutOfRangeException(nameof(index));
    }
}
```
AddFirst is O(1). AddLast in this example scans to the last node, so O(n); retaining a tail can optimize it. AddAfter and Remove return false for an absent value. Index access validates bounds, unlike returning the last node on an invalid index.

## 3. Doubly linked list
```csharp
sealed class DoublyList
{
    private sealed class Node
    {
        public int Value;
        public Node? Next, Prev;
        public Node(int value) => Value = value;
    }
    private Node? head, tail;

    public void AddLast(int value)
    {
        var node = new Node(value) { Prev = tail };
        if (tail is null) head = node;
        else tail.Next = node;
        tail = node;
    }
    public void AddFirst(int value)
    {
        var node = new Node(value) { Next = head };
        if (head is null) tail = node;
        else head.Prev = node;
        head = node;
    }
    public bool Remove(int value)
    {
        for (var p = head; p is not null; p = p.Next)
        {
            if (p.Value != value) continue;
            if (p.Prev is null) head = p.Next;
            else p.Prev.Next = p.Next;
            if (p.Next is null) tail = p.Prev;
            else p.Next.Prev = p.Prev;
            return true;
        }
        return false;
    }
}
```
Both endpoints allow O(1) insertion. After every operation, head.Prev and tail.Next must be null, and when one node remains both references identify that node. Searching by value still costs O(n). Removing the only node updates both head and tail.

## 4. Circular linked list
```csharp
using System.Collections.Generic;

sealed class RingList<T>
{
    private sealed class Node
    {
        public T Value;
        public Node? Next;
        public Node(T value) => Value = value;
    }
    private Node? tail;

    public void Add(T value)
    {
        var node = new Node(value);
        if (tail is null) node.Next = node;
        else { node.Next = tail.Next; tail.Next = node; }
        tail = node;
    }
    public bool Remove(T value)
    {
        if (tail is null) return false;
        var first = tail.Next!;
        var prev = tail;
        var p = first;
        do
        {
            if (EqualityComparer<T>.Default.Equals(p.Value, value))
            {
                if (p == prev) tail = null;
                else { prev.Next = p.Next; if (p == tail) tail = prev; }
                return true;
            }
            prev = p;
            p = p.Next!;
        } while (p != first);
        return false;
    }
    public IEnumerable<T> Values()
    {
        if (tail is null) yield break;
        var first = tail.Next!;
        var p = first;
        do { yield return p.Value; p = p.Next!; } while (p != first);
    }
}
```
This generic tail-based ring appends in O(1), with tail.Next as the first node. After removing the sole node, tail becomes null. Traversal stops once it returns to its starting node, rather than waiting for null.

## 5. Built-in `LinkedList<T>` and tests
```csharp
// In Program.cs with the classes above, using System and System.Collections.Generic:
var single = new SinglyList();
single.AddFirst(10); single.AddLast(30); single.AddAfter(10, 20);
Console.WriteLine(single.GetAt(1)); // 20
Console.WriteLine(single.Remove(99)); // False

var doubleList = new DoublyList();
doubleList.AddFirst(10); doubleList.AddLast(20);
doubleList.Remove(10); doubleList.Remove(20);
doubleList.AddFirst(30); // empty-to-nonempty transition

var ring = new RingList<int>();
ring.Add(10); ring.Add(20); ring.Add(30);
ring.Remove(20);
Console.WriteLine(string.Join(" -> ", ring.Values())); // 10 -> 30
ring.Remove(10); ring.Remove(30);
Console.WriteLine(string.Join(",", ring.Values())); // empty

var builtIn = new LinkedList<int>();
var first = builtIn.AddFirst(10);
builtIn.AddAfter(first, 20);
builtIn.AddLast(30);
builtIn.Remove(first);
Console.WriteLine(string.Join(",", builtIn)); // 20,30
```
The .NET `LinkedList<T>` is a doubly linked collection; it is not inherently circular. `List<T>` is a dynamic array, not a linked list. Use the built-in type for ordinary applications, implement your own for learning or exceptional requirements. Confirm missing values, empty structures, single nodes, head/tail removal and duplicates, and avoid mutating a collection while enumerating it.
