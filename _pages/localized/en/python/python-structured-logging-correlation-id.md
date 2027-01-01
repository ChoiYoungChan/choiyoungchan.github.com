---
layout: single
lang: en
locale: en-US
title: "Python structured logging and correlation IDs: trace concurrent requests"
excerpt: "Use standard logging and contextvars for per-request JSON logs, diagnostics and secret minimization."
description: "Use standard logging and contextvars for per-request JSON logs, diagnostics and secret minimization."
permalink: /en/python/python-structured-logging-correlation-id/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:43:20 +0900
last_modified_at: 2027-01-01 22:53:00 +0900
---

## What if an error cannot be linked to a request?

In a server processing concurrent requests, DB lookups, operations and errors from different requests interleave. Adding a correlation ID connects the relevant events into one trace.

Logs are not a place to copy raw business data. Record diagnostically useful identifiers and states without unnecessarily logging personal data, passwords or tokens.

## 1. ContextVar and a JSON log filter

```python
import asyncio
import contextvars
import json
import logging

request_id = contextvars.ContextVar("request_id", default="-")

class CorrelationFilter(logging.Filter):
    def filter(self, record):
        record.request_id = request_id.get()
        return True

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "timestamp": self.formatTime(record),
            "request_id": record.request_id,
            "message": record.getMessage()
        }, ensure_ascii=False)

logger = logging.getLogger("demo")
logger.setLevel(logging.INFO)
logger.propagate = False

handler = logging.StreamHandler()
handler.addFilter(CorrelationFilter())
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)

async def handle(rid):
    token = request_id.set(rid)
    try:
        logger.info("started")
        await asyncio.sleep(0.01)
        logger.info("completed")
    finally:
        request_id.reset(token)

async def main():
    await asyncio.gather(handle("req-001"), handle("req-002"))

asyncio.run(main())
```

Each asynchronous task reads request_id from its own context. Although output interleaves, searching one ID connects the associated started and completed events. Resetting the token in finally prevents it from leaking into subsequent scope.

## 2. Design diagnostic fields

| Field | Use |
|---|---|
| request_id | Connect events for one request |
| operation | Identify processing step |
| duration_ms | Diagnose bottlenecks |
| error_type | Classify faults |
| status | Distinguish success or failure |

Validate external IDs with a length and format limit. When forwarding IDs across a distributed system, define the trace-header standard and trust boundaries.

## 3. Values not to record

This formatter outputs message verbatim; it does not sanitize secrets inserted by callers. Define an application policy and allowlist fields rather than logging original inputs with API keys, tokens or personal information.

Avoid dumping external responses, headers or database connection strings in exceptions. Review access permissions and retention for production logs.

## 4. Verification

Run two asynchronous requests at the same time and ensure started/completed records contain the correct IDs. In exception paths, verify the same ID is logged and context.reset executes. Do not assume contextvars automatically propagates to separate processes or explicit thread pools; carry needed trace metadata across queues and service boundaries.

### Practical extension

Add duration_ms via a monotonic clock without logging the raw request. Filter secrets before formatting, then test a log captured from one failing and one successful request. In production, avoid registering handlers multiple times; otherwise duplicated messages can distort metrics.

## References

- [Python logging](https://docs.python.org/3/library/logging.html)
- [Python contextvars](https://docs.python.org/3/library/contextvars.html)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)
