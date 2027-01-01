---
layout: single
lang: ja
locale: ja-JP
title: "Trieによる接頭辞検索とオートコンプリート"
excerpt: "文字ノードでTrieを実装し、完全一致、候補生成、Unicodeの注意点を解説します。"
description: "文字ノードでTrieを実装し、完全一致、候補生成、Unicodeの注意点を解説します。"
permalink: /ja/data-structure/trie-prefix-autocomplete/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 入力途中で候補を探す
10万語をキー入力のたびに全検索するのは高コストです。Trieは共通の接頭辞をツリー経路で共有します。各ノードは次の文字に対応する子と、現在の経路が単語かを示すterminalを持ちます。catとcatalogではcatのノードは単語の終端かつ子も持ちます。

## 1. 挿入・完全一致・候補生成
```python
class Node:
    def __init__(self):
        self.children = {}
        self.terminal = False

class Trie:
    def __init__(self):
        self.root = Node()

    def insert(self, word: str):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = Node()
            node = node.children[ch]
        node.terminal = True

    def walk(self, prefix: str):
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def contains(self, word: str) -> bool:
        node = self.walk(word)
        return node is not None and node.terminal

    def complete(self, prefix: str, limit: int = 5):
        node = self.walk(prefix)
        if node is None or limit <= 0:
            return []
        results = []
        stack = [(node, prefix)]
        while stack and len(results) < limit:
            node, text = stack.pop()
            if node.terminal:
                results.append(text)
            for ch in sorted(node.children, reverse=True):
                stack.append((node.children[ch], text + ch))
        return results
```
```python
trie = Trie()
for word in ["car", "cat", "catalog", "dog"]:
    trie.insert(word)

assert trie.contains("cat")
assert not trie.contains("ca")
assert trie.complete("ca") == ["car", "cat", "catalog"]
assert trie.complete("cat", 1) == ["cat"]
assert trie.complete("z") == []
```
子を逆順にスタックへ積むと辞書順に取り出せます。ただしPythonの文字列比較はコードポイント順であり、言語固有の照合順と必ずしも一致しません。

## 2. 計算量と代替構造
長さLの単語の挿入・完全一致は平均O(L)、長さPの接頭辞の探索は平均O(P)です。候補列挙には訪問ノード数、文字列生成、子のソートに応じた追加費用があります。最悪空間は保存文字数に比例し、Python辞書やオブジェクトのオーバーヘッドもあります。静的な辞書ならソート配列と二分探索で接頭辞区間を取得する方法も十分です。データ規模、更新頻度、メモリ予算で選びます。

## 3. 多言語サービス
画面上同じUnicode文字でも異なるコードポイント列の場合があります。NFC正規化などの方針を決定し、挿入と検索で統一します。大文字小文字を区別しないならcasefoldを検討し、表示文字列は別に保持します。実運用では頻度、権限、文脈によるランキングも必要です。順位更新は接頭辞検索と別に設計します。

## 4. 検証
空接頭辞と件数制限、存在しない接頭辞、単語自身が接頭辞、重複語、合成・分解Unicodeをテストします。この実装は単語を一意に保存するため重複回数が必要なら頻度を保持します。上位k件のスコア順を保証するには、辞書順の少数候補を並べ替えるだけでなく部分木全体の順位を考慮します。

## 参考資料

- [Princeton Algorithms: Tries](https://algs4.cs.princeton.edu/52trie/)
- [Python unicodedata.normalize](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize)
