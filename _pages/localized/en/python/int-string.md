---
layout: single
lang: en
locale: en-US
title: "Python int and str: a beginner's guide to numbers and text"
excerpt: "Learn integer arithmetic, string indexing, methods, text processing and common pitfalls through executable Python examples."
description: "Learn integer arithmetic, string indexing, methods, text processing and common pitfalls through executable Python examples."
permalink: /en/python/int-string/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-11
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Two fundamental Python data types

Python provides many types; int and str are foundational. Integers represent exact whole numbers; strings represent Unicode text. Use the following examples to learn their operations and limitations.

## 1. Integers

An int represents positive, negative and zero whole numbers. Python integers have arbitrary precision, limited in practice by memory and execution cost.

### 1.1 Creation and arithmetic

```python
# Create integers
a = 10
b = -5
c = 0

# Basic arithmetic
print(a + b)  # Output: 5
print(a - b)  # Output: 15
print(a * b)  # Output: -50
print(a / b)  # Output: -2.0 (Division returns a float)
print(a // b) # Output: -2 (Floor division)
print(a % b)  # Output: 0 (Remainder)
print(a ** 2) # Output: 100 (Power)
```

For integer operands, / returns a float while // floors toward negative infinity; it is not truncation toward zero. For example, -7 // 3 is -3, and -7 % 3 is 2. Division by zero raises ZeroDivisionError.

### 1.2 Useful functions

- abs(x): absolute value.
- pow(x, y): x raised to y.
- divmod(x, y): quotient and remainder as a tuple.

```python
a = -10
print(abs(a))  # Output: 10

print(pow(2, 3))  # Output: 8

print(divmod(10, 3))  # Output: (3, 1)
```

### 1.3 Where integers are used

Arithmetic, loop counters and sequence indexing are common uses.

```python
# Loop example
for i in range(5):
    print(i)

# Indexing example
my_list = [10, 20, 30]
print(my_list[0])  # Output: 10
```

Large integers are not free: their operations and storage become more expensive as their bit length grows.

## 2. Strings

Python's string type is str, an immutable sequence of Unicode code points, not a mutable character array. Create a string using single or double quotes.

### 2.1 Operations and indexing

```python
# Create strings
s1 = 'Hello'
s2 = "World"

# Concatenation
print(s1 + s2)  # Output: HelloWorld

# Repetition
print(s1 * 3)  # Output: HelloHelloHello

# Length
print(len(s1))  # Output: 5

# String indexing
print(s1[0])  # Output: H
print(s1[-1]) # Output: o

# Slicing
print(s1[1:4]) # Output: ell
```

Negative indices count from the end; a slice excludes its stop index. Indexing outside the string raises IndexError. len() counts code points, not necessarily displayed glyphs or UTF-8 bytes.

### 2.2 Common methods

- upper()/lower(): case conversion.
- strip(): remove leading and trailing whitespace.
- split(sep): return a list of parts.
- find(sub): return the first index or -1 if absent.
- replace(old, new): return a new string with substitutions.

```python
s = "  Hello, World!  "
print(s.upper())  # Output:   HELLO, WORLD!
print(s.strip())  # Output: Hello, World!
print(s.split(","))  # Output: ['  Hello', ' World!  ']
print(s.find("World"))  # Output: 9
print(s.replace("World", "Python")) # Output: Hello, Python!
```

The replacement retains leading and trailing spaces. None of these methods modify the original string.

### 2.3 Input and file operations

```python
# User input example
name = input("Enter your name: ")
print("Hello, " + name + "!")

# File I/O example
with open("test.txt", "w", encoding="utf-8") as f:
    f.write("Hello, World!")

with open("test.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)
```

When constructing many string fragments, collect them in a list and use "".join(parts). Prefer f-strings for readable formatting. Use an explicit text encoding for interoperable files.

## 3. Choose the right representation

An integer is suitable for counts and exact whole-number identifiers that need arithmetic; keep postal codes and identifiers with leading zeros as strings. Convert input using int() only after considering invalid input, and catch ValueError when needed. The types serve different purposes but both provide efficient native operations.

## Reference

- [Python built-in types](https://docs.python.org/3/library/stdtypes.html)
