---
layout: single
lang: en
locale: en-US
title: "Python context managers: reliable resource management with with"
excerpt: "Implement enter/exit and contextlib, and manage files, sockets, locks and SQLite transactions correctly."
description: "Implement enter/exit and contextlib, and manage files, sockets, locks and SQLite transactions correctly."
permalink: /en/python/context-managers/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Resource cleanup around a block

A context manager runs setup and cleanup around a with statement, simplifying management of files, sockets and locks.

## 1. with

```python
with open("my_file.txt", "w", encoding="utf-8") as f:
    f.write("Hello, World!")
```

__enter__ runs before entering the block and may supply the as value. __exit__ receives exception details at exit. If __enter__ failed, __exit__ for that context is not called.

## 2. Custom class

```python
class MyContextManager:
    def __enter__(self):
        print("Entering context")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print("Exiting context")

with MyContextManager() as manager:
    print("Inside context")
```

Returning a truthy value from __exit__ suppresses the exception. Returning None or False permits normal propagation.

## 3. contextlib

contextmanager converts a generator into a context manager. closing wraps an object with close().

```python
from contextlib import contextmanager

@contextmanager
def my_context_manager():
    print("Entering context")
    try:
        yield
    finally:
        print("Exiting context")

with my_context_manager():
    print("Inside context")
```

The finally clause is essential: a statement after yield alone will not execute when the body throws.

## 4. Applications

### Files

```python
with open("my_file.txt", "r", encoding="utf-8") as f:
    contents = f.read()
    print(contents)
```

### Sockets

```python
import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.settimeout(5)
    s.connect(("www.example.com", 80))
    # Network code
```

The socket closes when leaving the block. This is only a connection demo.

### Thread locks

```python
import threading

lock = threading.Lock()
with lock:
    # Thread-safe critical section
    pass
```

### SQLite transactions and connection lifetime

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as conn:
    with conn:
        conn.execute("CREATE TABLE items(id INTEGER PRIMARY KEY)")
        conn.execute("INSERT INTO items VALUES(1)")
```

The SQLite Connection context manager commits/rolls back a transaction, but does not close the connection; closing handles its lifetime. This distinction is important when managing many DB resources.

## 5. Practice

Raise an exception inside each block and confirm cleanup. Test that the context manager never silently suppresses unexpected errors. Keep resource ownership explicit when transferring handles.

## Reference

- [Python contextlib](https://docs.python.org/3/library/contextlib.html)
- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html)
