---
layout: single
lang: en
locale: en-US
title: "Reliable LLM tool calling: idempotency keys and execution state machines"
excerpt: "Prevent duplicate side effects after retry or timeout using idempotency keys and persistent execution-state design."
description: "Prevent duplicate side effects after retry or timeout using idempotency keys and persistent execution-state design."
permalink: /en/ai/llm-tool-calling-idempotency/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What happens when an AI agent calls the same tool twice?

A language model in an agent can request search, data lookup or report creation through tool/function calling. If the connection fails before a report-generation result arrives, retrying might be necessary, but it may also create a duplicate report. Adding records to an external service may create duplicate data.

## Tool calling workflow

```text
User request
  → model selects tool
  → application validates arguments and request
  → execute tool
  → provide actual result to model
  → continue tasks or produce final response
```

The model's request is not proof of execution. The application tracks actual outcomes.

## Idempotency

Idempotency means repeating a logical operation does not change its intended effect after the first successful execution. For job JOB-001, return an existing report instead of creating another.

## Python proof of concept

```python
jobs = {}
created_documents = []

def create_report(job_id, title):
    # Return the existing result for the same job ID.
    if job_id in jobs:
        existing = jobs[job_id]
        if existing["title"] != title:
            raise ValueError("Job ID already used with other input")
        return existing

    result = {
        "job_id": job_id,
        "title": title,
        "status": "SUCCEEDED",
        "document_id": f"DOC-{len(created_documents) + 1}"
    }
    created_documents.append(result["document_id"])
    jobs[job_id] = result
    return result

first = create_report("JOB-001", "Quality report")
second = create_report("JOB-001", "Quality report")

print(first["document_id"])
print(second["document_id"])
print("Created:", len(created_documents))
```

Expected:

```text
DOC-1
DOC-1
Created: 1
```

Two requests created one document; using the same ID with a different title raises an error. An idempotency key identifies one logical business operation, not each transient network attempt.

## State machine

| State | Meaning |
| --- | --- |
| PENDING | Awaiting execution |
| RUNNING | Execution in progress |
| SUCCEEDED | Result confirmed |
| FAILED | Failure confirmed |
| UNKNOWN | Outcome not yet known |

```text
PENDING → RUNNING → SUCCEEDED
                  ├→ FAILED
                  └→ UNKNOWN
```

UNKNOWN is especially important. A remote service can fulfill a request without returning a response. Before retrying, consult the existing job ID or provider's execution record. Treating unknown as failed risks duplicated side effects.

## Production design

The in-memory example loses data across restarts and does not prevent concurrent duplicate creation. In production:

- Add a database unique constraint to the operation ID.
- Store state, request payload hash and execution results durably.
- Use atomic state transitions so workers cannot claim the same job concurrently.
- If the provider supports idempotency, retry the same logical operation with the same key.
- Reconcile uncertain outcomes before retrying.

If the provider does not support idempotency and the local transaction cannot encompass remote side effects, exactly-once execution is not guaranteed. Model tool selection and reliable execution are separate problems; build verification into execution state management.

## References
- [OpenAI API: Function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [Python SQLite transactions and rollback](/python/python-sqlite3-transaction-rollback/)
