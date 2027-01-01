---
layout: single
lang: en
locale: en-US
title: "Python lists and tuples: manage ordered data and understand mutability"
excerpt: "Learn list and tuple operations, examples, immutable structure, hashing and practical selection criteria."
description: "Learn list and tuple operations, examples, immutable structure, hashing and practical selection criteria."
permalink: /en/python/list-tuple/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Ordered collections in Python

Both lists and tuples keep elements in order and can contain mixed types. Use a list when the collection needs to change and a tuple when the sequence of references should remain fixed.

## 1. List: mutable sequence

### Creation and basic operations

```python
# Create a list
my_list = [1, 2, 3, "hello", True]

# Index access
print(my_list[0])  # Output: 1
print(my_list[-1]) # Output: True

# Modify an element
my_list[1] = 10
print(my_list) # Output: [1, 10, 3, "hello", True]

# Append an element
my_list.append(5)
print(my_list) # Output: [1, 10, 3, "hello", True, 5]

# Delete an element
del my_list[3]
print(my_list) # Output: [1, 10, 3, True, 5]
```

### Useful methods

- append(x) adds to the end; insert(i,x) inserts at an index.
- remove(x) deletes the first matching value.
- pop(i) removes and returns an element (default last).
- index(x) returns the first matching index.
- count(x) counts equal items.
- sort() and reverse() mutate the list in place.

```python
my_list = [3, 1, 4, 1, 5, 9, 2]

my_list.sort()
print(my_list) # Output: [1, 1, 2, 3, 4, 5, 9]

my_list.reverse()
print(my_list) # Output: [9, 5, 4, 3, 2, 1, 1]
```

sort() returns None. Use sorted(values) when a new list is desired.

### Common list use cases

Store and update ordered data, traverse it with for, pass lists into functions and return a transformed list.

```python
# Loop example
my_list = [1, 2, 3, 4, 5]
for item in my_list:
    print(item)

# Function example
def get_even_numbers(numbers):
    even_numbers = []
    for number in numbers:
        if number % 2 == 0:
            even_numbers.append(number)
    return even_numbers

my_list = [1, 2, 3, 4, 5, 6]
even_numbers = get_even_numbers(my_list)
print(even_numbers) # Output: [2, 4, 6]
```

A list comprehension is a concise alternative: [n for n in numbers if n % 2 == 0].

## 2. Tuple: fixed-length ordered sequence

### Creation and access

```python
# Create a tuple
my_tuple = (1, 2, 3, "hello", True)

# Index access
print(my_tuple[0])  # Output: 1
print(my_tuple[-1]) # Output: True

# Tuple items cannot be assigned, appended or removed.
# my_tuple[1] = 10 (Raises an error)
```

A singleton tuple requires a comma: (1,) rather than (1). The tuple's references cannot be replaced, but contained objects may remain mutable.

### Methods

index(x) and count(x) are useful read-only methods.

```python
my_tuple = (1, 2, 3, 1, 5)

print(my_tuple.index(3))  # Output: 2
print(my_tuple.count(1))  # Output: 2
```

### Use cases

Represent fixed-shape data, multiple function return values and dictionary keys when every component is hashable.

```python
# Function example
def get_coordinates():
    return (37.5665, 126.9780) # Seoul coordinates

coordinates = get_coordinates()
print(coordinates) # Output: (37.5665, 126.9780)
```

A tuple containing a list is not hashable, so it cannot be a dictionary key.

## 3. Compare the types

| Feature | list | tuple |
|---|---|---|
| Mutability | Mutable | Fixed references |
| Syntax | [] | (,) |
| Append/remove/assign items | Supported | Not supported |
| Memory | Often higher | Often lower in CPython |
| Speed | Depends on operation | Depends on operation |

Do not assume tuples are always faster. Measure the relevant operation and data size.

## 4. Conclusion and practical check

Use lists to collect dynamically changing results and tuples for fixed structure. Test whether a variable aliases the same list (b = a) or a new shallow copy (b = a.copy()); both differ from deep copying nested data.

## Reference

- [Python sequence types](https://docs.python.org/3/library/stdtypes.html#sequence-types-list-tuple-range)
