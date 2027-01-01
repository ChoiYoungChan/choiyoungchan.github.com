---
layout: single
lang: en
locale: en-US
title: "Trees: hierarchy, binary traversal and B-tree indexing in C#"
excerpt: "Distinguish general trees, BSTs, heaps and B-trees; implement traversals and balanced B-tree insertion."
description: "Distinguish general trees, BSTs, heaps and B-trees; implement traversals and balanced B-tree insertion."
permalink: /en/data-structure/tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-23
last_modified_at: 2027-01-01
---

## What is a tree?
A rooted tree models hierarchical parent-child relationships. It has one root, no cycles, and every non-root node has exactly one parent. Leaves have no children; depth is distance from the root, and height counts the longest downward path. Trees describe file systems, decision processes, game hierarchies and network topologies.
![Tree hierarchy showing parent and child nodes](https://github.com/user-attachments/assets/c919abf1-33bf-431f-9d84-e0cc3a71be94)

## 1. Tree types
| Structure | Properties | Typical use |
|---|---|---|
| General tree | Any number of children, no required key ordering | Hierarchy |
| Binary tree | At most two children, not necessarily ordered | Expression trees, traversal |
| Binary search tree | Ordered left and right subtrees | Search |
| Binary heap | Complete binary shape plus parent-child heap order | Priority queues |
| B-tree | Multiple sorted keys per node, bounded occupancy and equal leaf depth | Database/file-system indexes |

A general binary tree is not automatically sorted; the search tree adds that invariant. Node counts, shape, pointer representation and fanout determine memory usage rather than a fixed ranking among tree types. Balanced search trees offer efficient lookup, while deep unbalanced trees can reach linear height.

## 2. General tree in C#
```csharp
using System;
using System.Collections.Generic;

var root = new GeneralNode("root");
root.Children.Add(new GeneralNode("child_00"));
root.Children.Add(new GeneralNode("child_01"));
Console.WriteLine(root.Data);
foreach (var child in root.Children) Console.WriteLine(child.Data);

sealed class GeneralNode
{
    public string Data { get; }
    public List<GeneralNode> Children { get; } = new();
    public GeneralNode(string data) => Data = data;
}
```
This reproduces root with two named children. Iterating the children displays their labels rather than the collection type.

## 3. Binary tree traversals
```csharp
using System;
using System.Collections.Generic;

var root = new BinaryNode(0,
    new BinaryNode(1, new(3), new(5)),
    new BinaryNode(2, new(7), new(9)));
Console.WriteLine(string.Join(",", Walk(root, 0))); // 0,1,3,5,2,7,9
Console.WriteLine(string.Join(",", Walk(root, 1))); // 3,1,5,0,7,2,9
Console.WriteLine(string.Join(",", Walk(root, 2))); // 3,5,1,7,9,2,0

static IEnumerable<int> Walk(BinaryNode? node, int order)
{
    if (node is null) yield break;
    if (order == 0) yield return node.Data;
    foreach (int x in Walk(node.Left, order)) yield return x;
    if (order == 1) yield return node.Data;
    foreach (int x in Walk(node.Right, order)) yield return x;
    if (order == 2) yield return node.Data;
}
record BinaryNode(int Data, BinaryNode? Left = null, BinaryNode? Right = null);
```
Preorder visits root-left-right, inorder left-root-right, and postorder left-right-root. Each visits n nodes in O(n) time with recursive stack O(h). Inorder is sorted only when the tree meets the binary-search invariant. The illustrated numeric tree is intentionally a general binary tree.

## 4. B-tree insertion and search
A B-tree of minimum degree t ≥ 2 contains at most 2t−1 keys and 2t children per node, with at least t−1 keys in non-root nodes and all leaves at the same depth. Split full nodes before descending and promote the median to the parent. High fanout reduces page reads for large indexes.
```csharp
using System;
using System.Collections.Generic;

sealed class BTree
{
    private sealed class Node
    {
        public readonly List<int> Keys = new();
        public readonly List<Node> Children = new();
        public bool IsLeaf => Children.Count == 0;
    }

    private readonly int t;
    private Node root = new();
    public BTree(int degree)
    {
        if (degree < 2) throw new ArgumentOutOfRangeException(nameof(degree));
        t = degree;
    }
    private int MaxKeys => 2 * t - 1;

    public bool Contains(int key)
    {
        var node = root;
        while (true)
        {
            int i = node.Keys.BinarySearch(key);
            if (i >= 0) return true;
            if (node.IsLeaf) return false;
            node = node.Children[~i];
        }
    }

    public void Insert(int key)
    {
        if (Contains(key)) return;
        if (root.Keys.Count == MaxKeys)
        {
            var newRoot = new Node();
            newRoot.Children.Add(root);
            SplitChild(newRoot, 0);
            root = newRoot;
        }
        InsertNonFull(root, key);
    }
    private void SplitChild(Node parent, int i)
    {
        var full = parent.Children[i];
        int middle = full.Keys[t - 1];
        var right = new Node();
        right.Keys.AddRange(full.Keys.GetRange(t, t - 1));
        full.Keys.RemoveRange(t - 1, t);
        if (!full.IsLeaf)
        {
            right.Children.AddRange(full.Children.GetRange(t, t));
            full.Children.RemoveRange(t, t);
        }
        parent.Keys.Insert(i, middle);
        parent.Children.Insert(i + 1, right);
    }
    private void InsertNonFull(Node node, int key)
    {
        int i = ~node.Keys.BinarySearch(key); // duplicate checked by Insert
        if (node.IsLeaf)
        {
            node.Keys.Insert(i, key);
            return;
        }
        if (node.Children[i].Keys.Count == MaxKeys)
        {
            SplitChild(node, i);
            if (key > node.Keys[i]) i++;
        }
        InsertNonFull(node.Children[i], key);
    }

    public IEnumerable<int> Ordered() => Traverse(root);
    private static IEnumerable<int> Traverse(Node node)
    {
        for (int i = 0; i < node.Keys.Count; i++)
        {
            if (!node.IsLeaf)
                foreach (int key in Traverse(node.Children[i])) yield return key;
            yield return node.Keys[i];
        }
        if (!node.IsLeaf)
            foreach (int key in Traverse(node.Children[^1])) yield return key;
    }
}
```
```csharp
// Program.cs with the BTree type above:
using System;
using System.Collections.Generic;
using System.Linq;

var db = new Dictionary<int, string>
{
    [1] = "Sword", [2] = "Shield", [3] = "Potion"
};
var index = new BTree(3);
foreach (int id in db.Keys) index.Insert(id);
for (int id = 4; id <= 20; id++) index.Insert(id); // force splits
index.Insert(2); // duplicate ignored
int searchId = 2;
Console.WriteLine(index.Contains(searchId) &&
                  db.TryGetValue(searchId, out var item) ? item : "Not found");
if (!index.Ordered().SequenceEqual(Enumerable.Range(1, 20)))
    throw new Exception("B-tree order or insertion is incorrect");
Console.WriteLine(index.Contains(99)); // False
```
The game item example stores values in the map while the B-tree indexes IDs; search returns Shield. The extra keys ensure splitting is actually exercised. Contains checks the BinarySearch insertion position safely, and duplicate keys are ignored. This is a teaching implementation supporting insertion, search and ordered traversal, not B-tree deletion, on-disk pages or concurrency.

## 5. Verify the invariants
Check sorted keys, children count = keys+1 for internal nodes, occupancy, separator ranges and equal leaf depth after random insertions. Compare traversal and queries against a reference sorted collection. For deeper trees use iterative traversal where appropriate; managed nodes are reclaimed when unreachable. Actual disk indexes also need page sizing, durable I/O, transactions and concurrency control.
