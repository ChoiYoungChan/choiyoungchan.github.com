---
layout: single
lang: en
locale: en-US
title: "Aho–Corasick: scan multiple string patterns with a trie and failure links (C++)"
excerpt: "Build a deterministic automaton, understand failure and output links, and report overlapping matches."
description: "Build a deterministic automaton, understand failure and output links, and report overlapping matches."
permalink: /en/algorithm/aho-corasick/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-02-12
last_modified_at: 2027-01-01
---

## What is Aho–Corasick?
Aho–Corasick extends the intuition behind KMP to multiple patterns. A trie shares common prefixes of the patterns; failure links let the search fall back to the longest proper suffix that is also represented in the trie. Output lists identify the patterns matched by the current state or its suffixes. This is useful for matching dictionaries, text classification, sequence analysis and network monitoring.

![Aho–Corasick trie and failure-link illustration](https://github.com/user-attachments/assets/fd4a1f86-d895-4760-bd27-25acc6ce361b)
Source: [Aho–Corasick algorithm, Wikipedia](https://en.wikipedia.org/wiki/Aho%E2%80%93Corasick_algorithm).

## 1. Build the trie
For patterns he, she, his, hers:

~~~text
(root)
├─ h
│  ├─ e [he]
│  │  └─ r ─ s [hers]
│  └─ i ─ s [his]
└─ s ─ h ─ e [she]
~~~

Each complete pattern adds its identifier to the terminal node.

## 2. Build failure and output links
Use breadth-first traversal from the root so shorter prefixes have known failure transitions before their descendants. The failure link of state "sh" points to "h", that of "she" points to "he", and that of "his" points to "s". This is the longest represented proper suffix, not a rule based only on the final character. An output link can skip non-terminal suffix states and lead directly to the next terminal state.

## 3. Search once
For "ahishers", the automaton finds "his" at index 1, "she" at 3, "he" at 4, and "hers" at 4. These indices are zero-based. The "he" output is found at the suffix state of "she"; reporting all outputs is essential for overlapping patterns.

## Corrected C++ example
This example uses a dense 256-byte alphabet and vector-owned nodes to avoid manual memory leaks. It computes transitions by BFS and stores output links instead of copying lists for every suffix. Build once after inserting all patterns; the sample rejects empty and post-build insertions.

~~~cpp
#include <array>
#include <iostream>
#include <queue>
#include <string>
#include <vector>

class AhoCorasick {
    struct Node {
        std::array<int, 256> next;
        int fail = 0, outputLink = -1;
        std::vector<int> output;
        Node() { next.fill(-1); }
    };
    std::vector<Node> nodes{1};
    std::vector<std::string> patterns;
    bool built = false;
public:
    void insert(const std::string& p) {
        if (p.empty() || built) return;
        int v = 0;
        for (unsigned char c : p) {
            if (nodes[v].next[c] == -1) {
                nodes[v].next[c] = static_cast<int>(nodes.size());
                nodes.emplace_back();
            }
            v = nodes[v].next[c];
        }
        nodes[v].output.push_back(static_cast<int>(patterns.size()));
        patterns.push_back(p);
    }
    void build() {
        if (built) return;
        built = true;
        std::queue<int> q;
        for (int c = 0; c < 256; ++c) {
            int u = nodes[0].next[c];
            if (u == -1) nodes[0].next[c] = 0;
            else q.push(u);
        }
        while (!q.empty()) {
            int v = q.front(); q.pop();
            int f = nodes[v].fail;
            nodes[v].outputLink = !nodes[f].output.empty()
                ? f : nodes[f].outputLink;
            for (int c = 0; c < 256; ++c) {
                int u = nodes[v].next[c];
                if (u == -1) nodes[v].next[c] = nodes[f].next[c];
                else {
                    nodes[u].fail = nodes[f].next[c];
                    q.push(u);
                }
            }
        }
    }
    void search(const std::string& text) const {
        if (!built) return;
        int v = 0;
        for (std::size_t i = 0; i < text.size(); ++i) {
            v = nodes[v].next[static_cast<unsigned char>(text[i])];
            for (int u = v; u != -1; u = nodes[u].outputLink) {
                for (int id : nodes[u].output) {
                    const auto& p = patterns[id];
                    std::cout << p << " at " << i + 1 - p.size() << '\n';
                }
            }
        }
    }
};
int main() {
    AhoCorasick ac;
    for (const std::string p : {"he", "she", "his", "hers"}) ac.insert(p);
    ac.build();
    ac.search("ahishers");
}
~~~

Expected output:
~~~text
his at 1
she at 3
he at 4
hers at 4
~~~

## Complexity
Let M be total pattern length, S number of trie states (at most M+1), N text length, Σ alphabet size, and Z number of reported hits. Dense construction takes O(M+SΣ) time, O(SΣ+M) memory, and searching takes O(N+Z). With a fixed alphabet, this is linear in input plus output size. Omitting Z would ignore the possibility of many overlapping matches. Sparse maps can reduce memory but their transition costs and failure-building implementation affect the precise bound.

## When to use it
Aho–Corasick is useful when many patterns must be searched repeatedly in long texts. The up-front construction and transition memory may not be worthwhile for one short pattern (KMP or library search), small input, or constrained memory. Rabin–Karp is another option in some settings, with hash collisions needing verification. Sparse trie transitions, double-array tries and output links can reduce memory overhead when the alphabet is large.

The sample indexes bytes, not Unicode grapheme clusters. Normalize/decode consistently before matching multilingual text and maintain a mapping back to displayed positions if needed. For a single pattern see [KMP](/algorithm/kmp/).
