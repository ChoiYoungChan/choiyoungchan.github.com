---
layout: single
lang: en
locale: en-US
title: "Python modules and packages: organize, import and reuse your code"
excerpt: "Create modules, import names, use standard and third-party libraries and structure a simple package."
description: "Create modules, import names, use standard and third-party libraries and structure a simple package."
permalink: /en/python/module/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## Modules organize Python code

A module can contain functions, classes and values, usually in a .py file. Modules provide logical boundaries, independent namespaces and reusable code.

## 1. Create a module

Save this as my_module.py.

```python
# my_module.py
def greet(name):
    """Print a greeting."""
    print(f"Hello, {name}!")

pi = 3.14159
```

## 2. Import from another file

### Import the module

```python
import my_module

my_module.greet("Alice")  # Output: Hello, Alice!
print(my_module.pi)       # Output: 3.14159
```

### Import with an alias

```python
import my_module as mm

mm.greet("Bob")    # Output: Hello, Bob!
print(mm.pi)       # Output: 3.14159
```

### Import specific names

```python
from my_module import greet, pi

greet("Charlie")  # Output: Hello, Charlie!
print(pi)         # Output: 3.14159
```

Avoid from module import * in application code: it obscures name origins, and the exported names depend on __all__ or naming conventions.

## 3. Standard library modules

math provides mathematics, random pseudo-random generation, datetime date/time tools, os operating-system functions and sys interpreter information.

```python
import math

print(math.sqrt(16))  # Output: 4.0
```

For security tokens use secrets rather than random.

## 4. Install a third-party library

Use your intended virtual environment's Python interpreter.

```bash
python -m pip install requests
```

```python
import requests

response = requests.get("https://www.google.com", timeout=10)
print(response.status_code)  # Status code if the server responds
```

An HTTP status is not guaranteed to be 200; handle network errors and non-success responses.

## 5. Reuse a custom module and build a package

Save calculator.py:

```python
# calculator.py
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
```

Then import it from another script.

```python
import calculator

print(calculator.add(10, 5))     # Output: 15
print(calculator.subtract(10, 5)) # Output: 5
```

A conventional regular package contains __init__.py and one or more modules:

```
my_package/
    __init__.py
    module1.py
    module2.py
```

Python also supports namespace packages without __init__.py. A regular package can have an empty initializer. Guard executable demos with if __name__ == "__main__" to avoid running them during import.

## 6. Practice

Create the two example files in one directory and run the importing script. Avoid naming your file math.py or requests.py because it can shadow imported libraries. Pin dependencies as appropriate for reproducible environments.

## References

- [Python modules](https://docs.python.org/3/tutorial/modules.html)
- [Python virtual environments](https://docs.python.org/3/tutorial/venv.html)
