---
layout: single
lang: en
locale: en-US
title: "Python SQLite WAL: read snapshots and checkpoint trade-offs"
excerpt: "Reproduce snapshot isolation and understand how long reads affect SQLite WAL checkpoints."
description: "Reproduce snapshot isolation and understand how long reads affect SQLite WAL checkpoints."
permalink: /en/python/python-sqlite-wal-snapshot-checkpoint/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 12:00:10 +0900
last_modified_at: 2027-01-01 12:00:10 +0900
---

## What happens if data changes while a query is running?

A local business application may read a dashboard while a background job writes data. With SQLite write-ahead logging (WAL), changed pages go to a separate log so readers and a writer can coexist. This does not allow multiple concurrent write transactions: the database still permits one writer at a time.

## 1. Reproduce a read snapshot using two connections

This example uses a temporary database and explicitly starts and ends each transaction.

```python
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    path = Path(tmp) / "demo.db"
    writer = sqlite3.connect(path, isolation_level=None)
    reader = sqlite3.connect(path, isolation_level=None)
    try:
        assert writer.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
        writer.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY)")
        writer.execute("INSERT INTO jobs VALUES (1)")

        reader.execute("BEGIN")
        print(reader.execute("SELECT count(*) FROM jobs").fetchone()[0])
        writer.execute("BEGIN IMMEDIATE")
        writer.execute("INSERT INTO jobs VALUES (2)")
        writer.execute("COMMIT")
        print(reader.execute("SELECT count(*) FROM jobs").fetchone()[0])
        reader.execute("COMMIT")
        print(reader.execute("SELECT count(*) FROM jobs").fetchone()[0])

        print(writer.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone())
    finally:
        reader.close()
        writer.close()
```

Expect the first three lines to be 1, 1, 2. The snapshot established by the first query stays consistent after the other connection commits its INSERT. A new read after COMMIT sees the change. The last tuple indicates checkpoint status, log frame count, and checkpointed frame count; the exact counts vary.

## 2. Why long-lived read transactions matter

Checkpointing transfers changes from the WAL into the database file. If another connection retains an old snapshot, checkpointing may only advance partway and the log can grow. For example, read the data needed for a report, end the transaction, then perform formatting rather than keeping a transaction open while a screen remains visible.

## 3. What to measure in production

- Write transaction duration and SQLITE_BUSY frequency.
- WAL size and checkpointed frames.
- Median and 95th-percentile query latency.
- Durability requirements after power loss and the synchronous setting.

A higher busy timeout does not eliminate lock contention. Keep transactions short, and do not have multiple servers share a SQLite WAL database over a network filesystem. Copying just the database file while it is active can omit committed WAL data; use a consistent backup mechanism such as the SQLite backup API.

[SQLite WAL documentation](https://www.sqlite.org/wal.html) · [Python sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html)
