---
layout: single
lang: en
locale: en-US
title: "Greedy algorithms: coin change, activity selection and counterexamples (C++)"
excerpt: "Distinguish locally attractive choices from provably optimal greedy policies with two runnable examples."
description: "Distinguish locally attractive choices from provably optimal greedy policies with two runnable examples."
permalink: /en/algorithm/greedy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-15
last_modified_at: 2027-01-01
---

## What is a greedy algorithm?
A greedy algorithm makes a locally best choice at each stage without revisiting it. This can produce an efficient global optimum, but only when the structure of the problem justifies it. A locally optimal choice is not sufficient on its own.

Example: given 500, 100, 50 and 10 won coins, make 470 won. Skip the 500 coin; use four 100 coins (70 remains), one 50 coin (20 remains), then two 10 coins. Seven coins is optimal for this example. However, with denominations 1, 3, 4 and amount 6, greedy chooses 4+1+1 (three coins), while 3+3 uses only two.

![Illustration of greedy choices](https://github.com/user-attachments/assets/fdf7c306-2088-4a8a-a438-2bc93106a6d8)
Source: [Greedy algorithm, Wikipedia](https://en.wikipedia.org/wiki/Greedy_algorithm).

## Conditions for optimality
- Greedy-choice property: some optimal solution starts with the chosen local action.
- Optimal substructure: after that action, an optimal solution to the remaining subproblem can complete the global optimum.
- Matroids generalize independence structures for which weight-ordered greedy selection of a basis is optimal; mere optimal substructure does not imply greedy correctness.

A typical proof uses an exchange argument: take an optimal solution and exchange one of its choices for the greedy choice without worsening the objective. Then repeat on the reduced subproblem.

## Advantages and limitations
Greedy algorithms are often simple, memory-efficient and fast (sorting is frequently the dominant O(n log n) operation). They are excellent where the proof assumptions hold. They can be suboptimal without those assumptions, so define the objective, feasibility rules and local criterion precisely, look for counterexamples, and compare alternatives such as dynamic programming or divide-and-conquer.

## Example 1: coin change (C++)
The original C# language label was misleading; the example is C++. This version uses division and remainder rather than subtracting one coin at a time.

~~~cpp
#include <algorithm>
#include <functional>
#include <iostream>
#include <vector>

int main() {
    int remaining = 470, count = 0;
    std::vector<int> coins = {500,100,50,10};
    std::sort(coins.begin(), coins.end(), std::greater<int>());
    for (int c : coins) {
        count += remaining / c;
        remaining %= c;
    }
    if (remaining != 0) std::cout << "Exact change impossible\n";
    else std::cout << count << '\n'; // 7
}
~~~

This assumes positive denominations and unlimited coins. For arbitrary coin systems, use dynamic programming to minimize count rather than labeling greedy's output a minimum.

## Example 2: interval/activity selection (C++)
To maximize the number of non-overlapping meetings in one room, sort by finish time and accept the first compatible interval. Earliest finish leaves at least as much room for later meetings as any other choice.

~~~cpp
#include <algorithm>
#include <iostream>
#include <limits>
#include <vector>

struct Activity { int start, finish; };
int main() {
    std::vector<Activity> a = {
        {1,4}, {3,5}, {0,6}, {5,7}, {3,9}, {5,9}, {6,11}, {8,12}
    };
    std::sort(a.begin(), a.end(), [](const Activity& x, const Activity& y) {
        return x.finish < y.finish;
    });
    int last = std::numeric_limits<int>::min(), count = 0;
    for (const auto& x : a) {
        if (x.start >= last) {
            last = x.finish; ++count;
            std::cout << x.start << " - " << x.finish << '\n';
        }
    }
    std::cout << count << '\n'; // 3
}
~~~

The example selects (1,4), (5,7), (8,12), count 3. Empty input produces zero. Touching endpoints are compatible in this model. If meetings have different values or several rooms are available, this proof does not apply; use weighted interval scheduling or another appropriate algorithm.

## Practical decision checklist
Identify exactly what is optimized, specify the greedy choice, prove/exchange it or find a counterexample, verify edge cases, and only then depend on its result. [Kruskal](/algorithm/kruskal/) and [Prim](/algorithm/prim/) are examples with a cut-property proof.
