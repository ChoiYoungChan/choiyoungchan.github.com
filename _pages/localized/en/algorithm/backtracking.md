---
layout: single
lang: en
locale: en-US
title: "Backtracking in C++: pruning the N-Queens search space"
excerpt: "Explore state-space trees with depth-first search and safe pruning, using an N-Queens implementation and expected output."
description: "Explore state-space trees with depth-first search and safe pruning, using an N-Queens implementation and expected output."
permalink: /en/algorithm/backtracking/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-05
last_modified_at: 2027-01-01 22:40:00 +0900
---

## What is backtracking?

Backtracking systematically explores partial solutions as nodes of a state-space tree. Choose a candidate, check constraints, recurse to extend it, then undo the choice. When a constraint proves no valid completion is possible, prune that branch. This can dramatically reduce brute-force search, but the worst case may remain exponential.

A correct pruning rule eliminates only branches that cannot contain a valid solution. Backtracking can enumerate all solutions with that condition; stopping at the first solution changes the objective.

Applications include Sudoku, subsets, combinations, permutations, maze solving and N-Queens.

## N-Queens example

Place one queen per row. Two queens conflict when their columns match or the absolute column difference equals the row difference. The array col stores each row's chosen column. An invalid partial board is discarded immediately. After recursion, reset the chosen column so the search state remains explicit.

```cpp
#include <cstdlib>
#include <iostream>
#include <vector>

bool safe(const std::vector<int>& col, int row, int c) {
    for (int prev = 0; prev < row; ++prev)
        if (col[prev] == c || std::abs(col[prev]-c) == row-prev)
            return false;
    return true;
}
int search(std::vector<int>& col, int row) {
    int n = static_cast<int>(col.size());
    if (row == n) {
        for (int c : col) {
            for (int j=0; j<n; ++j) std::cout << (c==j ? "Q " : ". ");
            std::cout << '\n';
        }
        std::cout << '\n';
        return 1;
    }
    int count=0;
    for (int c=0; c<n; ++c) {
        if (!safe(col, row, c)) continue;
        col[row]=c;
        count += search(col, row+1);
        col[row]=-1;
    }
    return count;
}
int main() {
    std::vector<int> col(4, -1);
    int count = search(col, 0);
    std::cout << "solutions: " << count << '\n';
}
```

For N=4 the expected result is exactly two solutions, with column sequences [1,3,0,2] and [2,0,3,1]. N=2 and N=3 have no valid solution. Increasing N rapidly raises search cost. A more optimized implementation tracks occupied columns and both diagonal families with boolean arrays or bit masks, reducing each constraint check.

The recursion depth is N, not the number of visited search nodes. In a maze, likewise mark and restore path-specific state deliberately; permanent visited state is appropriate only when it matches the search objective.
