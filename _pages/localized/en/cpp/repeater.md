---
layout: single
lang: en
locale: en-US
title: "C++ loops: for, range-based for, while and do-while"
excerpt: "Choose the right loop form and avoid common reference and termination errors."
description: "Choose the right loop form and avoid common reference and termination errors."
permalink: /en/cpp/repeater/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-11-12
last_modified_at: 2027-01-01
---

## Why use loops?

Repeatedly printing a counter or processing array, vector and list elements by hand is tedious and does not adapt to changing input. A loop expresses the same operation and its termination condition explicitly.

## 1. for

The form is for (initialization; condition; increment) { body }. Initialization runs once, condition is checked before each iteration, and increment runs after the body. Any expression may be omitted, but both semicolons remain. for (;;) is infinite until a break or other control transfer. If omitting the increment, ensure the body advances the state.

## 2. Range-based for

C++11 range-for visits each element of a compatible range. for (auto n : values) copies each element; modifying n does not change values. for (auto& n : values) binds a reference and can modify the element. for (const auto& n : values) avoids a copy and enforces read-only access through that reference.

## 3. while

while(condition) checks the condition before executing the body. It corresponds to for (; condition;), and is convenient when the number of repetitions depends on input or evolving state.

## 4. do-while

do { body } while(condition); checks after the body, so it executes at least once. A menu or validated input prompt is a common use. The final semicolon is required. In the original example the condition was reversed; to accept numbers below six, repeat while the supplied number is at least six.

## Complete examples

```cpp
#include <iostream>
#include <array>

int main() {
    // Count-controlled loop
    for (int i = 0; i < 10; ++i) std::cout << i << ' ';
    std::cout << '\n';

    // Read into elements by reference
    std::array<int, 10> input{};
    for (auto& n : input) {
        if (!(std::cin >> n)) return 1;
    }
    int sum = 0;
    for (const auto& n : input) sum += n;
    std::cout << "sum = " << sum << '\n';

    // Same 0..9 iteration with while
    int i = 0;
    while (i < 10) std::cout << i++ << ' ';
    std::cout << '\n';

    int total = 0, j = 1;
    while (j <= 100) total += j++;
    std::cout << total << '\n'; // 5050

    // Prompt at least once; accept a number below 6
    int answer;
    do {
        std::cout << "Enter a number below 6: ";
        if (!(std::cin >> answer)) return 1;
    } while (answer >= 6);
}
```

Enter ten integers and then one or more answer values. The first and third loop print 0 through 9; the sum is the total of the ten inputs and the following total is always 5050. Failed input exits rather than entering an endless loop. Include boundary cases such as empty ranges, invalid numeric input and a first attempt that already satisfies the prompt.
