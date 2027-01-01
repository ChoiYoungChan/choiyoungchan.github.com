---
layout: single
lang: en
locale: en-US
title: "Python generators: stream and summarize large JSONL files"
excerpt: "Parse JSON Lines incrementally, separate invalid records and measure Python allocations with tracemalloc."
description: "Parse JSON Lines incrementally, separate invalid records and measure Python allocations with tracemalloc."
permalink: /en/python/python-streaming-jsonl-generator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:46:00 +0900
---

## Large files do not always need to fit in memory

Analyzing a log or dataset using readlines() puts every row in a list; memory grows with file size. If the output is a statistic or transformed file, process one row at a time.

JSON Lines has one JSON value per line, allowing independent parsing with a generator. Splitting an ordinary JSON array by line is generally incorrect.

## 1. A generator separating valid and invalid records

```python
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

def records(path: Path) -> Iterator[tuple[int, dict[str, Any] | None]]:
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, start=1):
            try:
                value = json.loads(line)
                if not isinstance(value, dict):
                    yield line_no, None
                else:
                    yield line_no, value
            except json.JSONDecodeError:
                yield line_no, None

def summarize(path: Path) -> tuple[int, int, int]:
    valid = invalid = total = 0
    for line_no, item in records(path):
        if item is None or type(item.get("amount")) is not int:
            invalid += 1
            print(f"invalid line: {line_no}")
            continue
        valid += 1
        total += item["amount"]
    return valid, invalid, total
```

yield suspends the function until iteration resumes. No list of records is accumulated. The example uses integer units for money; for fractional currency use Decimal or integer minor units.

## 2. Generate a test input

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    p = Path(tmp) / "data.jsonl"
    p.write_text(
        '{"amount": 10}\n'
        '{"amount": 20}\n'
        'not-json\n'
        '{"amount": true}\n'
        '[]\n',
        encoding="utf-8"
    )
    assert summarize(p) == (2, 3, 30)
```

Python's bool inherits from int, so isinstance(amount, int) accepts True. Direct type comparison meets this strict integer contract.

## 3. Complexity comparison

Let N be the total input bytes and L the longest row. Assuming decoded JSON object size scales with line length, streaming uses roughly O(L) working space. Accumulating every record in a list consumes O(N). Both generally read and parse proportional to input size; retaining objects incurs allocation and GC costs.

If one line itself is gigabytes long, streaming still needs to read it. Define a maximum record size where necessary.

## 4. Measure memory

```python
import tracemalloc

tracemalloc.start()
summarize(Path("data.jsonl"))
_, peak = tracemalloc.get_traced_memory()
print(f"Python allocations peak: {peak / 1024**2:.2f} MiB")
tracemalloc.stop()
```

Compare an implementation that reads a list with the same data, output logging, Python version and environment. tracemalloc measures tracked Python allocations rather than the entire process RSS.

## 5. Common mistakes

- list(records(path)) defeats the memory savings.
- A generator is consumed only once. Read again if needed, or accumulate multiple statistics during the first pass.
- Ending iteration early may postpone closing an open file. Use contextlib.closing when explicit closure is needed.
- Record error counts and line numbers rather than silently ignoring malformed rows.

First decide if all dataset objects must be held in memory. Otherwise connect reading and transformation into a streaming pipeline.

### Practical extension

Add counters for missing fields versus invalid JSON; create a fixture with a very long row to confirm your maximum-size policy. Use a separate error stream rather than printing large numbers of diagnostics during benchmarking. Verify both implementations have identical statistics before comparing peaks.

## References

- [Python yield expressions](https://docs.python.org/3/reference/expressions.html#yield-expressions)
- [Python json](https://docs.python.org/3/library/json.html)
- [Python tracemalloc](https://docs.python.org/3/library/tracemalloc.html)
