---
layout: single
lang: en
locale: en-US
title: "Trie data structures: prefix search and autocomplete"
excerpt: "Build a character trie, search exact words and generate ordered suggestions with Unicode considerations."
description: "Build a character trie, search exact words and generate ordered suggestions with Unicode considerations."
permalink: /en/data-structure/trie-prefix-autocomplete/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Find suggestions as a user types
Scanning 100,000 terms on every keystroke is expensive. A trie shares common prefixes through tree paths. Each node maps next characters to children and has a terminal flag indicating whether the path forms a word. With cat and catalog, the cat node is terminal and also has children.

## 1. Insert, search and complete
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
A stack with children pushed in reverse sorted order produces lexicographic output. Python string ordering is by code points and may not match locale-specific collation.

## 2. Complexity and alternative structures
Insertion and exact search take average O(L) for word length L. Following a prefix costs average O(P). Enumerating suggestions adds work proportional to visited nodes, generated suffix lengths and child sorting. The worst-case trie space is proportional to stored characters; Python dict/object overhead can be substantial. For a static dictionary, a sorted array and binary search for the prefix range may suffice. Consider data size, update frequency and memory budget.

## 3. Multilingual production search
Visually equivalent Unicode strings may have different code-point sequences. Decide whether to normalize to NFC and apply the same policy at insertion and lookup. Casefold can implement case-insensitive matching while retaining display text separately. Ranking may use frequency, permissions and context; choose a ranking update strategy and cost separately from prefix lookup.

## 4. Verification
Include an empty prefix with limited results, absent prefix, words that are also prefixes, duplicates and normalized composed/decomposed text. The implementation stores unique words; if duplicate frequency matters, store counts. For a ranked top-k interface, sorting a small lexicographic result is not sufficient to guarantee the top-k score across the entire subtree.

## References

- [Princeton Algorithms: Tries](https://algs4.cs.princeton.edu/52trie/)
- [Python unicodedata.normalize](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize)
