---
layout: single
lang: ja
locale: ja-JP
title: "木構造：階層、二分木の走査、C#のB木インデックス"
excerpt: "一般木、二分探索木、ヒープ、B木の違いと走査・B木挿入を実装します。"
description: "一般木、二分探索木、ヒープ、B木の違いと走査・B木挿入を実装します。"
permalink: /ja/data-structure/tree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-23
last_modified_at: 2027-01-01
---

## 木構造とは
根付き木は親子関係の階層を表します。根は一つで閉路がなく、根以外は親を一つ持ちます。葉は子を持たず、深さは根からの距離、高さは最長の下向き経路です。ファイルシステム、意思決定、ゲーム階層、ネットワーク構成に利用します。
![親子ノードの木階層](https://github.com/user-attachments/assets/c919abf1-33bf-431f-9d84-e0cc3a71be94)

## 1. 木の種類
| 構造 | 特性 | 用途 |
|---|---|---|
| 一般木 | 任意の子数、キー順序は必須でない | 階層 |
| 二分木 | 子は最大2、順序保証なし | 式木、走査 |
| 二分探索木 | 左右の部分木が整列条件を満たす | 検索 |
| 二分ヒープ | 完全二分木形状と親子のヒープ順 | 優先度付きキュー |
| B木 | ノード内に複数の整列キー、格納率制約、葉の深さが同じ | DB・ファイルシステムのインデックス |

一般の二分木が自動的に整列されるわけではなく、二分探索木がその不変条件を加えます。メモリ量はノード数、形状、参照方式、分岐数に依存します。平衡探索木は効率的ですが、非平衡で深い木は高さが線形になることがあります。

## 2. C#の一般木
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
元のrootと2つの子の例です。子の列挙時にコレクション型でなく各ラベルを出力します。

## 3. 二分木の走査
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
先行順序は根・左・右、間順序は左・根・右、後行順序は左・右・根です。全nノードをO(n)で訪問し、再帰スタックはO(h)です。間順序が整列するのは二分探索条件を満たす場合だけです。この数値の木は一般二分木です。

## 4. B木の挿入と検索
最小次数t ≥ 2のB木はノードあたり最大2t−1キー、2t子を持ち、根以外は最低t−1キー、葉は同じ深さです。満杯ノードを降りる前に分割して中央値を親へ昇格します。高い分岐数により大規模インデックスのページ読み込みを減らせます。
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
ゲームアイテム例では値をマップに保持しB木でIDを検索し、Shieldが得られます。追加キーによって分割も実際に発生します。ContainsはBinarySearchの挿入位置を安全に処理し、重複は無視します。これは挿入・検索・順序走査の学習実装であり、削除、ディスクページ、並行制御は未実装です。

## 5. 不変条件の検証
キーの整列、内部の子数=キー数+1、格納率、区間制約、全葉の同じ深さをランダム挿入後に確認します。参照の整列コレクションと走査・検索を比較し、深い木では必要に応じて反復走査を使います。管理ノードは到達不能でGC回収され、実ディスクのインデックスではページサイズ・永続I/O・トランザクション・並行制御も必要です。
