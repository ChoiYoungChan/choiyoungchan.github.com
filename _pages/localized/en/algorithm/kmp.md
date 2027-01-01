---
layout: single
lang: en
locale: en-US
title: "Knuth–Morris–Pratt (KMP) string search: LPS and C++ examples"
excerpt: "Build the longest proper prefix-suffix table and find all matching positions including overlaps in linear time."
description: "Build the longest proper prefix-suffix table and find all matching positions including overlaps in linear time."
permalink: /en/algorithm/kmp/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-19
last_modified_at: 2027-01-01
---

## What is KMP?
Knuth–Morris–Pratt searches a text T for a pattern P by reusing previously matched characters rather than restarting after a mismatch. It has two phases: preprocessing the pattern into an LPS (longest proper prefix which is also a suffix) table, then using that table to scan the text.

![KMP string search illustration](https://github.com/user-attachments/assets/a06be367-d3df-4fa9-a173-60abe5073bf0)
Source: [KMP pattern searching, GeeksforGeeks](https://www.geeksforgeeks.org/kmp-algorithm-for-pattern-searching/).

## LPS table
LPS[i] is the length of the longest proper prefix of P[0..i] that is also its suffix. The prefix and suffix must be shorter than the whole substring. For ABA, ABAB and ABABA, the lengths are 1, 2 and 3 respectively.

![LPS prefix and suffix illustration](https://github.com/user-attachments/assets/2ac9854d-2b28-4723-b06d-b559517ea245)

| Prefix considered | Matching proper prefix/suffix | LPS |
| --- | --- | --- |
| A | none | 0 |
| AB | none | 0 |
| ABA | A | 1 |
| ABAB | AB | 2 |
| ABABA | ABA | 3 |
| ABABAC | none | 0 |

![LPS computation table](https://github.com/user-attachments/assets/a4edecb1-aacb-4b44-a620-28b35b719e93)

The result for ABABAC is [0,0,1,2,3,0]. On a mismatch at pattern index j, following LPS[j−1] gives the length of another already-matched proper prefix. The text index need not move backward.

### Build LPS (C++)
~~~cpp
#include <iostream>
#include <string>
#include <vector>

std::vector<std::size_t> computeLPS(const std::string& p) {
    std::vector<std::size_t> lps(p.size(), 0);
    std::size_t len = 0, i = 1;
    while (i < p.size()) {
        if (p[i] == p[len]) lps[i++] = ++len;
        else if (len != 0) len = lps[len - 1];
        else lps[i++] = 0;
    }
    return lps;
}

int main() {
    for (auto n : computeLPS("ABABAC")) std::cout << n << ' ';
    std::cout << '\n';
}
~~~

Expected: 0 0 1 2 3 0. A nonzero len moves to its next possible border if the new character does not extend it.

## Search (C++)
Let i index text and j index pattern. Advance on equality; when mismatch occurs with j>0, shorten j with LPS[j−1], otherwise advance i. When j reaches pattern length, record i−j and fall back using LPS to retain overlapping matches.

~~~cpp
#include <iostream>
#include <string>
#include <vector>

std::vector<std::size_t> computeLPS(const std::string& p) {
    std::vector<std::size_t> lps(p.size(), 0);
    for (std::size_t i = 1, len = 0; i < p.size();) {
        if (p[i] == p[len]) lps[i++] = ++len;
        else if (len) len = lps[len - 1];
        else lps[i++] = 0;
    }
    return lps;
}
std::vector<std::size_t> search(const std::string& t,
                                const std::string& p) {
    std::vector<std::size_t> matches;
    if (p.empty()) return matches; // explicit policy: empty pattern ignored
    const auto lps = computeLPS(p);
    for (std::size_t i = 0, j = 0; i < t.size();) {
        if (t[i] == p[j]) {
            ++i; ++j;
            if (j == p.size()) {
                matches.push_back(i - j);
                j = lps[j - 1]; // retain overlapping suffix
            }
        } else if (j) j = lps[j - 1];
        else ++i;
    }
    return matches;
}
int main() {
    for (auto i : search("ABABDABACDABABCABAB", "ABABCABAB"))
        std::cout << "Match at " << i << '\n';
    for (auto i : search("AAAAA", "AAA"))
        std::cout << "Overlap at " << i << '\n';
}
~~~

Expected: Match at 10, followed by Overlap at 0, 1 and 2. Empty patterns are explicitly ignored by this API; another API can choose different semantics.

## Complexity and trade-offs
For text length N and pattern length M, preprocessing is O(M), search is O(N) excluding match output, and the table occupies O(M) additional space. The two pointers and fallback chain make total progress linear even on highly repetitive inputs. Naive search can require O(NM). For short single-use strings a simple library search might be faster in practice, while KMP provides a predictable upper bound.

For multiple independent patterns, consider [Aho–Corasick](/algorithm/aho-corasick/). For Unicode, the C++ code compares bytes; use consistent normalization, decoding and index mapping if user-visible character offsets are needed.
