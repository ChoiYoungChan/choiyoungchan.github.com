---
layout: single
lang: en
locale: en-US
title: "Retry pattern for transient API failures: exponential backoff and full jitter"
excerpt: "Design bounded retries with randomized delays, deadlines, idempotency and deterministic Python tests."
description: "Design bounded retries with randomized delays, deadlines, idempotency and deterministic Python tests."
permalink: /en/design-pattern/retry-exponential-backoff-full-jitter/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 13:33:25 +0900
last_modified_at: 2027-01-01 13:33:25 +0900
---

## What if trying to recover from transient failures makes the outage worse?

An external API may succeed on a second attempt after a 503 response or connection timeout. But if every client retries at the same fixed interval, a recovering server receives synchronized bursts. For example, 1,000 clients that fail simultaneously and retry after one second may create a burst of 1,000 extra requests.

Retries can improve reliability, but endless loops hinder recovery. Classify failures and bound both elapsed time and the number of attempts.

## 1. Exponential backoff with full jitter

Let i start at zero for the first retry, b be the base delay and C be the upper cap.

```text
upper(i) = min(C, b × 2^i)
delay(i) ~ Uniform(0, upper(i))
E[delay(i)] = upper(i) / 2
```

With b=0.2 seconds and C=1 second, the first ranges are [0, 0.2], [0, 0.4], [0, 0.8], then [0, 1.0]. A fixed delay groups simultaneous failures together again; randomized sleeps distribute the timing. This does not guarantee success or rule out overload under every workload.

## 2. Bound both the attempts and the overall time

Connection/response timeouts and an overall operation deadline are distinct. Four attempts with three seconds each could take 12 seconds even before backoff. If the entire operation has a three-second budget, each attempt receives only the remaining time.

This Python example is independent of a particular HTTP library. It passes the remaining budget to operation; a real network implementation must use that value for appropriate I/O timeouts.

```python
import random
import time

class TransientError(Exception):
    pass

def retry(operation, *, attempts=4, budget=3.0, base=0.2,
          cap=1.0, clock=time.monotonic, sleep=time.sleep,
          rng=random.random):
    if attempts < 1 or budget <= 0 or base <= 0 or cap <= 0:
        raise ValueError("invalid retry policy")

    deadline = clock() + budget
    for i in range(attempts):
        remaining = deadline - clock()
        if remaining <= 0:
            raise TimeoutError("retry budget exhausted")
        try:
            return operation(remaining)
        except TransientError:
            if i == attempts - 1:
                raise
            delay = rng() * min(cap, base * 2**i)
            if delay >= deadline - clock():
                raise TimeoutError("no time for another attempt")
            sleep(delay)

# deterministic test with a virtual clock
now = [0.0]
calls = []
def clock():
    return now[0]
def sleep(seconds):
    now[0] += seconds
def operation(timeout):
    calls.append(timeout)
    if len(calls) < 3:
        raise TransientError("temporary outage")
    return "OK"

assert retry(operation, clock=clock, sleep=sleep,
             rng=lambda: 0.5) == "OK"
assert len(calls) == 3
assert abs(now[0] - 0.3) < 1e-9
print("OK, attempts:", len(calls), "wait:", round(now[0], 2))
```

The expected output is `OK, attempts: 3 wait: 0.3`. A virtual clock eliminates real sleeping in the test. Only TransientError is retried, and errors such as invalid inputs are propagated. The wrapper alone cannot forcibly interrupt blocking code inside operation.

## 3. Which requests can be repeated?

| Scenario | Default response |
|---|---|
| Transient connection failure | Consider a retry within the remaining budget |
| Temporary server 503 | Apply backoff and server instructions |
| 429 | Interpret Retry-After when present and respect the limit |
| 400 invalid request | Do not repeat until inputs are corrected |
| Authorization error | Check access state rather than looping |
| Payment or order timeout | Reconcile transaction state; guard against duplicates |

The server might have processed an order before its response was lost. For payments or creation requests, use server-supported idempotency keys or a request-status query. Creating a new business operation ID is not the same as retrying. The example does not implement Retry-After; handle it in the actual HTTP adapter.

## 4. Retries multiply across service layers

In A→B→C, if each layer attempts a call three times including the first try, up to 3³=27 downstream calls can result. Centralize retries at one layer or share a single attempt budget. Also check whether an SDK is already retrying beneath your application logic.

Circuit breakers and concurrency limits serve different purposes. Backoff adjusts when additional requests happen; concurrency limits restrict how many requests run simultaneously. Persistent failures may require reducing incoming load itself.

## 5. Measure and test failure scenarios

Test first-attempt success, success after failure, exhaustion of all attempts, deadline exhaustion and errors that must not be retried. In integration tests, inject repeated 503s and timeouts and record actual request count and whether concurrent retries arrive in bursts.

Useful metrics are terminal success rate, first-attempt failure rate, attempts per original request, end-to-end p95/p99 latency and deadline exhaustion. Higher success with sharply increasing cost and latency is not necessarily an improvement.

## References

- [AWS Builders' Library: Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
- [AWS Architecture Blog: Exponential Backoff And Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)
