---
layout: single
lang: en
locale: en-US
title: "Python contextvars: isolate request IDs in asyncio"
excerpt: "Reproduce ContextVar set/reset, create_task context copying, and concurrent request isolation."
description: "Reproduce ContextVar set/reset, create_task context copying, and concurrent request isolation."
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /en/python/python-contextvars-async-request-context/
---

Several HTTP requests can interleave on one event-loop thread. A global request ID may then mix logs or audit records from different requests. ContextVar is useful for cross-cutting metadata that is inconvenient to pass through every function.

![Reproduce ContextVar set/reset, create_task context copying, and concurrent request isolation.](/assets/images/coding/2027-01-02-python-contextvars-async-request-context-en.svg)

## 1. Logical context per task

A module global is shared across the process. Thread-local storage distinguishes threads, but many asyncio tasks may run on one thread. A ContextVar lookup uses the current logical context. asyncio.create_task copies the current context when it creates a task. Changing a binding in one task does not overwrite another task’s binding.

set returns a token that restores the previous binding. Use reset(token) in finally to close the scope even on exceptions or cancellation. A token belongs to a specific variable and context; use it once.

## 2. Runnable Python 3.8+ example

Two requests yield execution through asyncio.sleep(0). Verify each child gets its own ID and the outer context retains the initial value. No third-party packages are required.

```python
import asyncio
from contextvars import ContextVar

request_id = ContextVar("request_id", default="outside")

async def work():
    await asyncio.sleep(0)
    return request_id.get()

async def handle(name):
    token = request_id.set(name)
    try:
        child = asyncio.create_task(work())
        return await child
    finally:
        request_id.reset(token)

async def main():
    results = await asyncio.gather(handle("A"), handle("B"))
    assert results == ["A", "B"]
    assert request_id.get() == "outside"
    print(results, request_id.get())

asyncio.run(main())
```

**Expected output**

```text
['A', 'B'] outside
```

## 3. Snapshots and shared mutable values

A copied context copies bindings, not a deep copy of their values. If tasks receive the same list or dictionary, mutation can still affect both. Use immutable strings or records, or manage value ownership independently. Changing a parent binding after creating a child does not change the child’s copied binding.

A background task may retain the creation-time context after a request finishes. Do not keep closed request objects or authentication tokens in long-lived task contexts. Context propagation to thread pools and processes depends on the execution mechanism. asyncio.to_thread propagates the current context; do not assume automatic propagation for arbitrary executors or separate processes.

## 4. Logging and operational tests

A logging filter can read request_id.get(), removing repeated ID parameters from lower layers. For authorization, prefer explicit user and permission data rather than context variables as the sole source of authority.

- Launch 100 concurrent requests and assert each ID matches its input.
- Test context reset on cancellation and exceptions.
- Test nested set/reset restoration.
- Start background tasks with an independent ID or explicitly chosen context.

ContextVar helps convey task-local metadata; it does not synchronize shared mutable objects.

## References

- [Python / asyncio](https://docs.python.org/3/library/contextvars.html)
