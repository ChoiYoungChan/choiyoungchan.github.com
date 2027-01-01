---
layout: single
lang: en
locale: en-US
title: "Circuit Breaker: preventing cascading failures in distributed services"
excerpt: "Understand the Closed, Open and Half-Open transitions, retry limits and unit tests in Python."
description: "Understand the Closed, Open and Half-Open transitions, retry limits and unit tests in Python."
permalink: /en/design-pattern/circuit-breaker-resilience/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:45:00 +0900
---

## What happens when a failed dependency keeps receiving calls?

Suppose an order service calls a payment API that takes 30 seconds to respond. If every failing request is immediately retried, work accumulates before the API can recover, exhausting connection pools and worker threads. Retrying alone cannot contain an outage.

A circuit breaker detects repeated failures, temporarily stops external calls and fails fast. Later, it uses limited probe calls to determine whether the dependency is ready again.

## 1. Three states

| State | Meaning | Transition |
|---|---|---|
| Closed | Allow requests | Open when the consecutive failure threshold is reached |
| Open | Reject immediately | Half-Open after the cooldown |
| Half-Open | Permit limited probes | Close on success; Open on failure |

Choose meaningful failure criteria for each dependency. Counting validation or authorization errors as network failures could unnecessarily cut off a healthy service.

## 2. Learning implementation in Python

```python
class CircuitOpen(Exception):
    pass

class CircuitBreaker:
    def __init__(self, threshold, cooldown, clock):
        self.threshold = threshold
        self.cooldown = cooldown
        self.clock = clock
        self.failures = 0
        self.state = "closed"
        self.opened_at = None

    def call(self, operation):
        if self.state == "open":
            if self.clock() - self.opened_at < self.cooldown:
                raise CircuitOpen("temporarily unavailable")
            self.state = "half-open"

        try:
            result = operation()
        except (TimeoutError, ConnectionError):
            self.failures += 1
            if self.state == "half-open" or self.failures >= self.threshold:
                self.state = "open"
                self.opened_at = self.clock()
            raise

        self.failures = 0
        self.opened_at = None
        self.state = "closed"
        return result
```

This sequential example assumes positive thresholds and cooldowns. A concurrent server must synchronize state transitions and bound the number of Half-Open probes. Prefer a mature library in production.

## 3. Unit testing without waiting

```python
time = [0.0]
breaker = CircuitBreaker(2, 10.0, lambda: time[0])
calls = [0]

def failing():
    calls[0] += 1
    raise TimeoutError()

for _ in range(2):
    try:
        breaker.call(failing)
    except TimeoutError:
        pass

assert breaker.state == "open"
try:
    breaker.call(failing)
except CircuitOpen:
    pass

assert calls[0] == 2  # No extra external call occurred.
time[0] += 11.0
assert breaker.call(lambda: "OK") == "OK"
assert breaker.state == "closed"
```

Injecting a fake clock tests transitions without sleeping for ten seconds. In production use a monotonic clock to avoid wall-clock jumps.

## 4. Retry, timeout and bulkhead serve different purposes

- Timeout bounds the time spent on an individual request.
- Retry makes another attempt after a transient failure.
- Circuit breaker prevents additional calls during a detected outage.
- Bulkhead separates resource pools or concurrency limits so one failure cannot consume everything.

Bound attempts and total waiting time. If a write disconnects before the client sees the result, the remote service may already have executed it. Use domain-specific idempotency keys to prevent duplicate orders or charges.

## 5. Production metrics

Track opens, real calls, rejected calls, latency distribution and Half-Open successes per dependency. Do not blindly lower the threshold whenever the error rate rises. Separate validation, permission and availability errors, then evaluate recovery time and successful throughput.

### Practical checklist

- Confirm that a downstream failure does not exhaust the upstream pool.
- Run the fake-clock test with a failing Half-Open probe.
- Set circuit scope by dependency or endpoint instead of sharing one breaker across unrelated providers.
- Test cancellation and measure how much load returns after each recovery window.

## References

- [Azure Architecture Center: Circuit Breaker pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
- [Azure Architecture Center: Retry pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)
