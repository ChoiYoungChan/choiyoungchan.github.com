---
layout: single
lang: en
locale: en-US
title: "Python dictionaries and booleans: keys, values and truthiness"
excerpt: "Learn dict operations, JSON data, bool conversion, control flow, and modern dictionary ordering."
description: "Learn dict operations, JSON data, bool conversion, control flow, and modern dictionary ordering."
permalink: /en/python/dictionary-bool/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Two important Python concepts

Dictionaries organize data by key; booleans represent true/false conditions for controlling execution. Both are foundational.

## 1. Dictionary: key-value mapping

A dict maps keys to values. The average lookup cost is constant for well-distributed hashable keys. Since Python 3.7, insertion order is guaranteed; it is not a sorted collection.

### Create and update dictionaries

```python
# Create a dictionary
my_dict = {"name": "John", "age": 30, "city": "New York"}

# Access a value
print(my_dict["name"])  # Output: John

# Update a value
my_dict["age"] = 31

# Add a new key-value pair
my_dict["job"] = "Engineer"

# Delete a value
del my_dict["city"]

# Print dictionary
print(my_dict)  # Output: {'name': 'John', 'age': 31, 'job': 'Engineer'}
```

### Useful methods

- keys(), values(), items() return dynamic views; items yields key-value tuples when iterated.
- get(key, default) returns a value or the default when missing.
- update(other) merges key-value pairs, replacing equal keys.

```python
my_dict = {"name": "John", "age": 30}

print(my_dict.keys())  # Output: dict_keys(['name', 'age'])
print(my_dict.values())  # Output: dict_values(['John', 30])
print(my_dict.items())  # Output: dict_items([('name', 'John'), ('age', 30)])

print(my_dict.get("city", "Unknown"))  # Output: Unknown

my_dict.update({"city": "New York", "job": "Engineer"})
print(my_dict)  # Output: {'name': 'John', 'age': 30, 'city': 'New York', 'job': 'Engineer'}
```

### Applications

Configuration, records and JSON payloads are natural use cases.

```python
# Configuration example
config = {"host": "localhost", "port": 8080, "debug": True}

# Database record example
user = {"id": 123, "name": "Alice", "email": "alice@example.com"}

# JSON example
import json

json_data = '{"name": "Bob", "age": 25}'
data = json.loads(json_data)
print(data["name"])  # Output: Bob
```

Keys must be hashable and unique. Strings, integers and tuples of hashable values work; a tuple containing a list does not. Updating an existing key preserves its insertion position. Use sorted() for a defined sorted order; do not rely on hash-table internals. Accessing d[key] for a missing key raises KeyError.

## 2. Booleans and truthiness

bool expresses True or False, and conditional statements evaluate truthiness.

### Creation and operations

```python
# Create boolean values
is_true = True
is_false = False

# Comparison
x = 10
y = 5
print(x > y)  # Output: True
print(x == y)  # Output: False

# Logical operations
print(is_true and is_false)  # Output: False
print(is_true or is_false)  # Output: True
print(not is_true)  # Output: False
```

### Truth-value testing

False, None, numeric zero and empty collections or strings are falsy; ordinary nonempty values are truthy. Custom objects can define __bool__ or __len__.

```python
print(bool(0))  # Output: False
print(bool("Hello"))  # Output: True
print(bool([]))  # Output: False
print(bool([1, 2, 3]))  # Output: True
```

### Uses in control flow and functions

```python
# Condition example
age = 20
if age >= 19:
    print("Adult.")
else:
    print("Minor.")

# Loop example
count = 0
while count < 5:
    print(count)
    count += 1

# Function example
def is_even(number):
    return number % 2 == 0

print(is_even(4))  # Output: True
print(is_even(7))  # Output: False
```

The age example uses a sample threshold, not a universal legal rule. Booleans are case-sensitive: True and False. == compares values, while is compares identity; use if condition naturally rather than if condition == True. Note bool("False") is True because the string is nonempty. Parse user text explicitly rather than casting it indiscriminately.

## 3. Practical test

Try retrieving a missing key using get and direct indexing, then add the key with a value of 0. Observe that if data.get("key") cannot distinguish an absent key from a valid falsy value. Use membership when existence matters.

## Reference

- [Python built-in types](https://docs.python.org/3/library/stdtypes.html)
