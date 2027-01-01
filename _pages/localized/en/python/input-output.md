---
layout: single
lang: en
locale: en-US
title: "Python input and output: interactive programs, formatting and file output"
excerpt: "Practice input conversion, multiple values, print formatting, file output, a calculator and validation."
description: "Practice input conversion, multiple values, print formatting, file output, a calculator and validation."
permalink: /en/python/input-output/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Interactive Python programs

Input receives data from users and output displays the result. Learn to convert input, produce useful text and build a small interactive program.

## 1. Receive input

### input()

The built-in input() reads a line as a string and strips its trailing newline.

```python
name = input("Enter your name: ")
print("Hello, " + name + "!")
```

### Convert the type

To accept a number, convert the returned string. Invalid numbers cause ValueError.

```python
age = int(input("Enter your age: "))
print("Next year you will be " + str(age + 1) + " years old.")
```

### Read multiple values

split() separates whitespace-delimited values; two target names require exactly two results.

```python
a, b = input("Enter two numbers separated by a space: ").split()
a = int(a)
b = int(b)
print("Sum:", a + b)
```

## 2. Display results

### print()

Pass values separated by commas. The default separator is one space.

```python
print("Hello, World!")
print("Name:", name, "Age:", age)
```

### Formatting

An f-string, available from Python 3.6, interpolates values into a string.

```python
print(f"Name: {name}, Age: {age}")
```

The format() method is another approach.

```python
print("Name: {}, Age: {}".format(name, age))
```

### Write to a file

```python
with open("output.txt", "w", encoding="utf-8") as f:
    print("Hello, File!", file=f)
```

The with statement closes the file even if an exception occurs. Mode "w" truncates the existing file; choose "a" to append.

## 3. Apply input and output

### Calculator with error handling

```python
try:
    num1 = float(input("Enter the first number: "))
    operator = input("Enter an operator (+, -, *, /): ").strip()
    num2 = float(input("Enter the second number: "))
    if operator == "+":
        result = num1 + num2
    elif operator == "-":
        result = num1 - num2
    elif operator == "*":
        result = num1 * num2
    elif operator == "/":
        result = num1 / num2
    else:
        raise ValueError("Invalid operator")
    print("Result:", result)
except (ValueError, ZeroDivisionError) as exc:
    print("Invalid calculation:", exc)
```

The example originally used unconditional division; here a zero divisor and invalid numbers produce an explanation instead of a traceback. Try 10 / 2 and 10 / 0.

### User information

```python
name = input("Enter your name: ")
age = int(input("Enter your age: "))
city = input("Enter your city: ")

print(f"User information: name={name}, age={age}, city={city}")
```

## 4. Summary

input always returns text, print displays values, and formatting combines text with data. Validate input at the boundary, provide clear error messages and choose text-file encodings explicitly.

## Reference

- [Python built-in functions: input and print](https://docs.python.org/3/library/functions.html)
