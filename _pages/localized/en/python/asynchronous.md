---
layout: single
lang: en
locale: en-US
title: "Python asynchronous programming: asyncio, coroutines and non-blocking I/O"
excerpt: "Learn asyncio, coroutines, futures, concurrent execution and asynchronous HTTP and file examples."
description: "Learn asyncio, coroutines, futures, concurrent execution and asynchronous HTTP and file examples."
permalink: /en/python/asynchronous/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## Why asynchronous programming?

An asynchronous program can make progress on another task while waiting for I/O. This is useful for network-heavy workloads but does not automatically accelerate CPU-bound calculations. Cooperative scheduling requires tasks to yield at await points.

## 1. asyncio fundamentals

The event loop schedules tasks and callbacks.

```python
import asyncio

async def main():
    print("Hello, Async!")

asyncio.run(main())
```

A coroutine is created by calling an async def function; await it or schedule a task to execute it.

```python
import asyncio

async def fetch_data():
    print("Fetching data...")
    await asyncio.sleep(1)  # Wait for one second
    print("Data fetched!")
    return "Data"

async def main():
    data = await fetch_data()
    print(data)

asyncio.run(main())
```

A Future represents an eventual result; a Task schedules a coroutine and is Future-like. Awaiting a coroutine directly executes it within the current task.

## 2. Define and call an async function

```python
async def my_async_function():
    # Perform asynchronous work
    await asyncio.sleep(1)
    return "Result"
```

```python
async def main():
    result = await my_async_function()
    print(result)

asyncio.run(main())
```

Run together with import asyncio. Await alone does not make two calls concurrent. Compare:

```python
async def parallel():
    return await asyncio.gather(my_async_function(), my_async_function())
```

This overlaps the two sleep operations rather than waiting for each sequentially.

## 3. HTTP using aiohttp

Install python -m pip install aiohttp.

```python
import asyncio
import aiohttp

async def fetch_url(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
            response.raise_for_status()
            return await response.text()

async def main():
    url = "https://www.example.com"
    data = await fetch_url(url)
    print(data[:100])  # Print first 100 characters

asyncio.run(main())
```

For many requests, reuse a ClientSession and bound concurrency. Handle timeout, connection and HTTP status errors explicitly.

## 4. File I/O using aiofiles

Install python -m pip install aiofiles.

```python
import asyncio
import aiofiles

async def read_file(filename):
    async with aiofiles.open(filename, mode='r', encoding='utf-8') as f:
        contents = await f.read()
        return contents

async def main():
    contents = await read_file("my_file.txt")
    print(contents[:100])  # Print first 100 characters

asyncio.run(main())
```

Create my_file.txt first. aiofiles uses a thread pool for blocking file operations; ordinary file APIs do not become non-blocking merely by appearing inside async def.

## 5. Conclusion and test

Measure the sequential and gathered versions with time.perf_counter(). Verify failure propagation and cancellation, and avoid blocking calls like time.sleep() in coroutines. Choose thread/process execution for appropriate blocking I/O or CPU-heavy work.

## References

- [Python asyncio](https://docs.python.org/3/library/asyncio.html)
- [aiohttp client quickstart](https://docs.aiohttp.org/en/stable/client_quickstart.html)
