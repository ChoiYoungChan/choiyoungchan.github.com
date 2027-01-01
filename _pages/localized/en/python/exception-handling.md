---
layout: single
lang: en
locale: en-US
title: "Python exception handling: try, except, else, finally and chained errors"
excerpt: "Handle expected failures, release resources, create domain exceptions and preserve tracebacks."
description: "Handle expected failures, release resources, create domain exceptions and preserve tracebacks."
permalink: /en/python/exception-handling/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## What is an exception?

An exception interrupts ordinary execution, such as when opening a missing file or dividing by zero. Python searches the call stack for a handler; an unhandled exception may terminate the program with a traceback.

## 1. Basic try and except

Place potentially failing code in try, and handling code in except.

```python
try:
    # Code that may raise an exception
    result = 10 / 0
except ZeroDivisionError:
    # Handle the exception
    print("Cannot divide by zero.")
```

Division by zero raises ZeroDivisionError.

## 2. Multiple exceptions

```python
try:
    num = int(input("Enter a number: "))
    result = 10 / num
    print(result)
except ValueError:
    print("Invalid input. Enter a number.")
except ZeroDivisionError:
    print("Cannot divide by zero.")
```

Choose specific exceptions first. except Exception covers most ordinary application errors but not BaseException subclasses such as KeyboardInterrupt and SystemExit.

```python
try:
    # Code that may raise an exception
    ...
except Exception as e:
    print(f"Exception: {e}")
```

Catch only what you can handle, and never silently return a success result for an unexpected failure.

## 3. else and finally

else executes after a successful try block.

```python
try:
    num = int(input("Enter a number: "))
    result = 10 / num
except ValueError:
    print("Invalid input. Enter a number.")
except ZeroDivisionError:
    print("Cannot divide by zero.")
else:
    print(f"Result: {result}")
```

finally executes during normal exit and exception unwinding, making it useful for cleanup.

```python
f = None
try:
    f = open("test.txt", "r", encoding="utf-8")
    print(f.read())
except FileNotFoundError:
    print("File not found.")
finally:
    if f is not None:
        f.close()
```

Use a context manager (with) for file resources in ordinary code.

## 4. Custom exceptions

```python
class MyError(Exception):
    pass

try:
    raise MyError("Custom exception raised")
except MyError as e:
    print(f"Custom exception: {e}")
```

The inherited Exception constructor keeps the message available through str(e).

## 5. File and network examples

```python
try:
    with open("data.txt", "r", encoding="utf-8") as f:
        data = f.read()
except FileNotFoundError:
    print("File not found.")
except IOError:
    print("File I/O error")
```

```python
import requests

try:
    response = requests.get("https://www.example.com", timeout=10)
    response.raise_for_status()  # Raise for HTTP error status
except requests.exceptions.RequestException as e:
    print(f"Network error: {e}")
```

The requests example requires the requests package. It bounds the timeout and raises for unsuccessful HTTP status codes; not every exception is retryable.

## 6. Re-raise and chain causes

Convert low-level errors to a domain exception while retaining the cause.

```python
class ConfigError(Exception):
    pass

def parse_port(raw: str) -> int:
    try:
        port = int(raw)
    except ValueError as exc:
        raise ConfigError("Port must be an integer") from exc
    if not 1 <= port <= 65535:
        raise ConfigError("Port out of range")
    return port

assert parse_port("8080") == 8080
try:
    parse_port("abc")
except ConfigError as exc:
    assert isinstance(exc.__cause__, ValueError)
```

Use bare raise to preserve the original traceback for errors you cannot handle. If retries are appropriate for transient network errors, set attempt and time limits. Logging a failure and returning a success value prevents callers from recognizing the outage.

## 7. Practice

Test a missing filename, invalid integer and a zero divisor. Confirm resources are closed and unexpected exceptions propagate. Use the exception class to communicate failure instead of parsing its human-readable message.

## Reference

- [Python Errors and Exceptions](https://docs.python.org/3/tutorial/errors.html)
