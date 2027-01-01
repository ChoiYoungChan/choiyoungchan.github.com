---
layout: single
lang: ja
locale: ja-JP
title: "連結リスト：C#で単方向・双方向・循環リストを実装"
excerpt: "ノード接続と削除、空リストの処理を実装し、標準LinkedListと比較します。"
description: "ノード接続と削除、空リストの処理を実装し、標準LinkedListと比較します。"
permalink: /ja/data-structure/linked-list/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-23
last_modified_at: 2027-01-01
---

## 概要
連結リストはデータを持つノードを参照で接続する構造です。単方向ノードはnext、双方向ノードはprevも保持し、循環リストでは末尾が先頭につながります。木、グラフ、キャッシュの基礎にもなりますが、添字参照やキャッシュ局所性は通常配列が有利です。

## 1. トレードオフ
必要なノードと（必要に応じて）直前ノードが既知なら挿入・削除はO(1)です。値や添字の探索はO(n)です。ノードごとの参照・割り当ての負担があり、接続変更が誤ると後続データを失います。head、tail、端点の不変条件を明確にします。

## 2. 単方向連結リスト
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
AddFirstはO(1)、例のAddLastは末尾まで走査するのでO(n)です。tailを保持すれば最適化できます。AddAfterとRemoveは存在しない値でfalseを返します。不正添字は末尾ノードを誤返却せず境界検査します。

## 3. 双方向連結リスト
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
両端への挿入はO(1)です。各操作後にhead.Prev、tail.Nextはnull、1ノードの場合はheadとtailが同じノードを参照します。値の探索は依然O(n)です。最後の1ノードを削除すると両参照を更新します。

## 4. 循環連結リスト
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
ジェネリックなtail方式はO(1)で末尾へ追加し、tail.Nextが先頭です。1ノードのみの削除後はtailがnullになります。列挙はnullを待つのではなく開始ノードに戻ったら終了します。

## 5. 標準`LinkedList<T>`と検証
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
.NETの`LinkedList<T>`は双方向連結コレクションで標準では循環していません。`List<T>`は動的配列で、連結リストとは異なります。一般の用途では標準型を使用し、自作は学習・特殊な要件に活用します。不在値、空、1ノード、両端の削除、重複をテストし、列挙中の変更は避けます。
