---
layout: single
lang: en
locale: en-US
title: "Python if, elif and else: control program flow with conditions"
excerpt: "Learn conditional statements using passing scores, parity, temperature and a demonstration login."
description: "Learn conditional statements using passing scores, parity, temperature and a demonstration login."
permalink: /en/python/ifelifelse/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## Choose code according to conditions

Python's if, elif and else select which block executes based on a condition's truth value.

## 1. if: a single condition

```python
score = 80

if score >= 60:
    print("Passed.")
```

When score is at least 60 the message prints. No block executes when it is false.

## 2. else: fallback

```python
score = 40

if score >= 60:
    print("Passed.")
else:
    print("Failed.")
```

The score is below 60, so the failure branch executes.

## 3. elif: several alternatives

```python
score = 75

if score >= 90:
    print("A grade")
elif score >= 80:
    print("B grade")
elif score >= 70:
    print("C grade")
else:
    print("D grade")
```

The first true branch wins. Score 75 is below 80 but at least 70, so C prints. Order thresholds from strongest to weakest.

## 4. Examples

### Odd or even

```python
num = int(input("Enter an integer: "))

if num % 2 == 0:
    print("Even.")
else:
    print("Odd.")
```

### Temperature

```python
temperature = float(input("Enter the temperature: "))

if temperature >= 30:
    print("Too hot!")
elif temperature >= 20:
    print("Comfortable weather.")
else:
    print("A little cold.")
```

### Demonstration login

```python
username = input("Enter username: ")
password = input("Enter password: ")

if username == "admin" and password == "1234":
    print("Login succeeded!")
elif username == "admin":
    print("Incorrect password.")
else:
    print("Unknown user.")
```

This is only a branching exercise, not a production authentication system. Do not hard-code passwords or expose whether a username exists. Real applications use salted password hashing and generic failures.

## 5. Things to remember

Indentation defines blocks. elif follows if or another elif; one optional else appears last. Conditions evaluate truthiness, so an empty string is false even if not literally False. A series of independent if statements can run several branches; if/elif/else runs at most one.

## 6. Practice

Test each grade boundary (59, 60, 69, 70, 79, 80, 89, 90), including the exact threshold. Parse numeric input with try/except ValueError when invalid input is possible.

## Reference

- [Python control flow](https://docs.python.org/3/tutorial/controlflow.html)
