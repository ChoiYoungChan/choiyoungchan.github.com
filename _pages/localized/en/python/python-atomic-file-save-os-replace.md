---
layout: single
lang: en
locale: en-US
title: "Python: protect file saves with a temporary file and os.replace"
excerpt: "Write and validate a same-directory temporary JSON file, flush, fsync and replace it; test serialization failure."
description: "Write and validate a same-directory temporary JSON file, flush, fsync and replace it; test serialization failure."
permalink: /en/python/python-atomic-file-save-os-replace/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:37:49 +0900
last_modified_at: 2027-01-01 13:08:24 +0900
---

## What if the program exits immediately after Save?

Opening a settings file in write mode truncates its previous content. If the process exits before writing the new JSON, the incomplete file can break the next startup.

Instead of overwriting directly, write a temporary file in the same directory, validate it and atomically replace the destination name. Durability against power loss also requires understanding the environment and filesystem guarantees.

## 1. Python implementation

```python
import json
import os
import tempfile
from pathlib import Path

def save_json(path: Path, value: dict) -> None:
    path = Path(path)
    encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
    temporary = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8",
            dir=path.parent, prefix=f".{path.name}.",
            delete=False
        ) as f:
            temporary = Path(f.name)
            f.write(encoded)
            f.flush()
            os.fsync(f.fileno())

        # Validate the closed JSON, then replace
        with temporary.open(encoding="utf-8") as f:
            json.load(f)

        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
```

The same directory reduces cross-filesystem rename failures. On Windows, the temporary file is closed before replacement.

## 2. Test the behavior

```python
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    p = Path(folder) / "settings.json"
    save_json(p, {"language": "ko", "zoom": 100})
    save_json(p, {"language": "en", "zoom": 125})
    assert json.loads(p.read_text(encoding="utf-8"))["zoom"] == 125

    before = p.read_bytes()
    try:
        save_json(p, {"invalid": float("nan")})
    except ValueError:
        pass
    assert p.read_bytes() == before
```

The second test introduces serialization failure and checks the existing file remains unchanged. For stronger tests, mock temporary-file write and os.replace failures. Forced process-termination tests should run only in disposable directories.

## 3. Atomic replacement is not the same as durable storage

When os.replace succeeds under supported conditions, the destination filename points to the replacement. Readers will not see a half-written replacement. Whether the filesystem and storage device preserve everything across power loss is a separate matter.

On POSIX, fsync of the parent directory after the replacement may be needed, with guarantees depending on the filesystem. Permissions, owner, ACLs and metadata may differ from the previous file, so applications requiring preservation must implement a policy.

## 4. Concurrent saves

If two processes replace the same settings file at once, both files may individually be complete but the last replacement can overwrite earlier changes. For multiple writers consider locking or version-based compare-and-swap. This technique is not a substitute for a multi-file database transaction.

## References

- [Python os.replace](https://docs.python.org/3/library/os.html#os.replace)
- [Python os.fsync](https://docs.python.org/3/library/os.html#os.fsync)
- [Python tempfile](https://docs.python.org/3/library/tempfile.html)
