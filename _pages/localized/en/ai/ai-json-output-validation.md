---
layout: single
lang: en
locale: en-US
title: "Validate LLM JSON responses: processing structured output in Python"
excerpt: "Validate syntax, required fields, types and value ranges before saving AI-generated JSON."
description: "Validate syntax, required fields, types and value ranges before saving AI-generated JSON."
permalink: /en/ai/ai-json-output-validation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 20:11:47 +0900
---

## Problems when using AI responses as data

LLMs can reduce repetitive work by categorizing inquiries or extracting information from text. Asking for JSON in a prompt does not prevent missing fields or changed types. A priority specified as an integer between 1 and 5 may instead be returned as the string "high", causing downstream code to fail.

**Successful JSON parsing is not the same as valid application data.** Define an output contract, validate it, and only then pass it to business logic.

## 1. Define the output contract

| Field | Rule |
| --- | --- |
| category | billing, support, or other |
| priority | Integer 1–5 |
| summary | Nonblank string, at most 200 characters |
| Additional fields | Not allowed |

If the AI API supports structured output based on JSON Schema, pass the contract as a schema. Separate business-level validation is still needed.

## 2. Implement it with Python's standard library

json.loads() converts a JSON string into a Python object. Successful conversion does not mean the rules above are met.

```python
import json

def validate_reply(raw: str) -> dict:
    if len(raw.encode("utf-8")) > 10_000:
        raise ValueError("Response too large")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON") from exc

    if not isinstance(data, dict):
        raise ValueError("Expected an object")
    if set(data) != {"category", "priority", "summary"}:
        raise ValueError("Unexpected or missing field")
    if data["category"] not in ("billing", "support", "other"):
        raise ValueError("Invalid category")

    priority = data["priority"]
    if type(priority) is not int or not 1 <= priority <= 5:
        raise ValueError("Invalid priority")

    summary = data["summary"]
    if not isinstance(summary, str):
        raise ValueError("Summary must be a string")
    if not summary.strip() or len(summary) > 200:
        raise ValueError("Invalid summary length")
    return data
```

The reason for type(priority) is int is that bool is a subclass of int in Python. isinstance(True, int) returns True, so strict integer validation excludes booleans. A size limit also prevents parsing excessively large responses.

## 3. Compare valid and invalid input

Append the following to the same file and run it.

```python
samples = [
    '{"category":"support","priority":3,"summary":"Login error"}',
    '{"category":"support","priority":"3","summary":"Login error"}',
    '{"category":"billing","priority":9,"summary":"Billing inquiry"}',
    '{"category":"other","priority":true,"summary":"Inquiry"}',
    '{"category":"support","priority":1}'
]

for sample in samples:
    try:
        print("OK", validate_reply(sample))
    except ValueError as exc:
        print("ERROR", exc)
```

Expected output:

```text
OK {'category': 'support', 'priority': 3, 'summary': 'Login error'}
ERROR Invalid priority
ERROR Invalid priority
ERROR Invalid priority
ERROR Unexpected or missing field
```

The second input is valid JSON syntax but violates the contract because priority is a string. The fourth input is a valid JSON boolean, but it is unsuitable for the application's defined priority.

## 4. Handle failures

- Syntax or structural errors: use structured output and bounded retries where possible.
- Business-rule mismatches: record failure rather than guessing values.
- Fact checking: compare the content with sources even when its format is correct.
- Payments and data changes: do not interpret unverified model output directly as execution instructions.

Field validation checks only this contract; it is not a universal JSON Schema validator that catches every issue such as duplicate JSON keys. Consider a dedicated schema tool at larger scale.

## Key takeaway

Separating AI generation from application validation and storage makes failures easier to detect and diagnose. Design the contract and failure handling rather than hiding errors with repeated calls.

- [Python documentation: json](https://docs.python.org/3/library/json.html)
- [Validate AI-generated code using Git diff and unit tests](/ai/ai-coding-git-diff-test/)
