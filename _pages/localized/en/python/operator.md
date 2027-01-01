---
layout: single
lang: en
locale: en-US
title: "Python operators: arithmetic, comparisons, logic, bits and precedence"
excerpt: "Explore fundamental Python operators through practical examples, including important precedence and identity distinctions."
description: "Explore fundamental Python operators through practical examples, including important precedence and identity distinctions."
permalink: /en/python/operator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-11
last_modified_at: 2027-01-01 22:53:00 +0900
---

## A practical guide to Python operators

Operators express calculations and relationships between values. The following examples cover arithmetic, comparisons, logic, assignment, bit operations, membership, identity and precedence.

## 1. Arithmetic operators

+ adds, - subtracts, * multiplies, / divides, // floors the quotient, % returns the remainder, and ** raises to a power.

```python
a = 10
b = 3

print(a + b)  # Output: 13
print(a - b)  # Output: 7
print(a * b)  # Output: 30
print(a / b)  # Output: 3.3333333333333335
print(a // b) # Output: 3
print(a % b)  # Output: 1
print(a ** b) # Output: 1000
```

For integers / returns float. Floor division rounds toward negative infinity, so -7 // 3 == -3.

## 2. Comparison operators

== and != compare equality, > and < order values; >= and <= include equality.

```python
a = 10
b = 5

print(a == b)  # Output: False
print(a != b)  # Output: True
print(a > b)   # Output: True
print(a < b)   # Output: False
print(a >= b)  # Output: True
print(a <= b)  # Output: False
```

Python supports chained comparisons such as 1 <= x < 10.

## 3. Logical operators

and evaluates its second operand only if the first is truthy, or only if the first is falsy, and not negates truthiness.

```python
a = True
b = False

print(a and b)  # Output: False
print(a or b)   # Output: True
print(not a)   # Output: False
```

Unlike not, and and or return an operand, not always a bool: [] or [1] yields [1].

## 4. Assignment

= binds a name. +=, -=, *=, /=, //=, %= and **= combine arithmetic with assignment.

```python
a = 10
a += 5  # a = a + 5
print(a)  # Output: 15

a -= 3  # a = a - 3
print(a)  # Output: 12

a *= 2  # a = a * 2
print(a)  # Output: 24

a /= 4  # a = a / 4
print(a)  # Output: 6.0
```

For mutable objects an augmented assignment can mutate an existing object rather than replacing it.

## 5. Bitwise operators

& is bitwise AND, | OR, ^ XOR, ~ complement, << left shift, >> right shift.

```python
a = 10  # binary: 1010
b = 3   # binary: 0011

print(a & b)  # Output: 2 (binary: 0010)
print(a | b)  # Output: 11 (binary: 1011)
print(a ^ b)  # Output: 9 (binary: 1001)
print(~a)   # Output: -11 (~a == -a - 1)
print(a << 1) # Output: 20 (binary: 10100)
print(a >> 1) # Output: 5 (binary: 0101)
```

Python treats negative values as if represented using unbounded signed two's complement for bitwise operations. A bit mask can represent compact flags; use 1 << position for a flag.

## 6. Membership operators

in tests whether a value is present, not in tests absence.

```python
my_list = [1, 2, 3, 4, 5]

print(3 in my_list)     # Output: True
print(6 not in my_list) # Output: True
```

For dictionaries membership checks keys; for strings it tests substrings.

## 7. Identity operators

is tests whether two names refer to the same object; is not tests the opposite.

```python
a = [1, 2, 3]
b = a
c = [1, 2, 3]

print(a is b)     # Output: True
print(a is c)     # Output: False
print(a is not c) # Output: True
```

a == c is True even though a is c is False. Use is None for the singleton None and == for value comparisons.

## 8. Precedence

The relevant expression precedence, high to low:

1. Parenthesized/grouped expressions and calls/subscriptions
2. ** (right-associative; unary behavior is asymmetric)
3. Unary +, -, ~
4. *, /, //, %, @
5. +, -
6. <<, >>
7. &
8. ^
9. |
10. Comparisons, in/not in, is/is not
11. not
12. and
13. or

Assignment statements such as = and += are not part of this expression precedence. Other constructs (conditional expressions, lambda and :=) also exist. Use explicit parentheses in complicated expressions.

## 9. Practice

Predict -2 ** 2, (-2) ** 2 and 2 ** -1 before running them. Then compare equality and identity of two equal lists, and show how short-circuit evaluation prevents division by zero in x != 0 and 10 / x > 1.

## Reference

- [Python operator precedence](https://docs.python.org/3/reference/expressions.html#operator-precedence)
