---
layout: single
lang: en
locale: en-US
title: "Python asyncio TaskGroup and Semaphore: manage task lifetimes and concurrency"
excerpt: "Practice Python 3.11 structured concurrency, failure propagation, bounded concurrency and request timeouts."
description: "Practice Python 3.11 structured concurrency, failure propagation, bounded concurrency and request timeouts."
permalink: /en/python/python-taskgroup-semaphore/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Starting every asynchronous task does not always improve throughput

Starting 100 API requests at once can overwhelm connection counts, server capacity or provider quotas. Consider also whether other tasks continue running after one fails.

Python 3.11 TaskGroup manages task lifetimes within one block; Semaphore limits how many tasks can execute a section concurrently.

## 1. Allow up to four concurrent operations

```python
import asyncio

async def fetch_one(i: int) -> str:
    await asyncio.sleep(0.05)
    return f"result-{i}"

async def run(ids: list[int], limit: int = 4) -> dict[int, str]:
    if limit <= 0:
        raise ValueError("limit must be positive")

    lock = asyncio.Semaphore(limit)
    results: dict[int, str] = {}

    async def worker(i: int):
        async with lock:
            async with asyncio.timeout(1.0):
                results[i] = await fetch_one(i)

    async with asyncio.TaskGroup() as group:
        for i in ids:
            group.create_task(worker(i))

    return results

if __name__ == "__main__":
    print(asyncio.run(run(list(range(20)))))
```

On normal TaskGroup exit all child tasks have completed. At most four fetch_one calls execute together. The timeout begins after semaphore acquisition, so it bounds processing time rather than time spent waiting for capacity.

## 2. Failure propagation and cancellation

An exception other than CancelledError in a TaskGroup child cancels its peers and is propagated at exit as an ExceptionGroup. Reproduce the behavior with:

```python
async def fail():
    raise ValueError("invalid response")

async def test_failure():
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(fail())
            group.create_task(asyncio.sleep(100))
    except* ValueError as errors:
        print(len(errors.exceptions))
        
asyncio.run(test_failure())
```

For batches requiring independent success/failure, catch and record expected request failures within each worker. Indiscriminately swallowing exceptions or suppressing CancelledError can break structured concurrency's shutdown semantics.

## 3. Concurrency is not request rate

Semaphore(4) allows four simultaneous calls. If a request finishes in 10 ms, hundreds can start per second. An API allowing ten per second requires a token bucket or time-interval limiter as well.

This implementation also creates one task per input. Millions of items may consume substantial memory; combine asyncio.Queue(maxsize=...) with a fixed worker count to bound the backlog.

## 4. Experiment and observe

- Compare runtime and concurrency for limits 1, 4 and 16.
- Update an active counter at each fetch start and finish and verify the maximum remains within the limit.
- Delay some requests beyond one second; observe TimeoutError and cancellation.
- When adding retries, account for total time budgets and idempotency.

Performance acceptance should include quotas, error rates, queue time and absence of dangling tasks at shutdown, not just throughput.

### Additional verification

Instrument separate timestamps for queue arrival, acquisition and completion. This distinction reveals overloaded workers even when API response times remain fast. Avoid unbounded task creation when consuming a long stream.

## References

- [Python TaskGroup and cancellation](https://docs.python.org/3/library/asyncio-task.html#task-groups)
- [Python Semaphore](https://docs.python.org/3/library/asyncio-sync.html#semaphore)
- [Python asyncio Queue](https://docs.python.org/3/library/asyncio-queue.html)
