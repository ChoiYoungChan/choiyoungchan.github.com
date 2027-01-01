---
layout: single
lang: en
locale: en-US
title: "Python dataclass: frozen, slots, default_factory and value objects"
excerpt: "Practice dataclass generated methods, mutable-default isolation, hash contracts and runtime validation."
description: "Practice dataclass generated methods, mutable-default isolation, hash contracts and runtime validation."
permalink: /en/python/python-dataclass-frozen-slots/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:46:00 +0900
---

## Reduce repetitive code for data-holding classes

When converting API responses to internal models, writing constructors, comparison and debugging methods repeatedly is unnecessary. Python's dataclass generates selected methods from declared fields. Type annotations, however, do not automatically validate runtime input.

## 1. Use default_factory to isolate mutable defaults

```python
from dataclasses import dataclass, field

@dataclass
class Job:
    id: str
    labels: list[str] = field(default_factory=list)

a = Job("first")
b = Job("second")
a.labels.append("urgent")
assert b.labels == []
```

default_factory calls the supplied function when an instance is created, making a separate list. This prevents instances from sharing the same mutable default and defers allocation until needed.

## 2. Represent identifiers as value objects

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class ProductKey:
    seller_id: str
    sku: str

    def __post_init__(self):
        if not self.seller_id or not self.sku:
            raise ValueError("seller_id and sku required")

p = ProductKey("seller-001", "SKU-A")
q = ProductKey("seller-001", "SKU-A")
assert p == q
assert len({p, q}) == 1
```

frozen=True generates behavior that prohibits field assignment and suits basic value objects. slots=True typically avoids a per-instance __dict__, making the structure explicit and reducing memory (Python 3.10+). Some inheritance arrangements still retain a dictionary.

## 3. Frozen does not mean deeply immutable

```python
@dataclass(frozen=True)
class Config:
    tags: list[str]

c = Config(["default"])
c.tags.append("new")  # The inner list is still mutable.
```

Use immutable containers such as tuple[str, ...] and ensure their elements are immutable. Although Config is frozen, its list is unhashable, so hash(c) fails. Do not use objects whose hash changes during their lifetime as dict keys or set elements.

```python
@dataclass(frozen=True, slots=True)
class TagConfig:
    tags: tuple[str, ...]

cfg = TagConfig(("default", "new"))
assert cfg in {cfg}
```

## 4. Distinguish external input from internal value objects

```python
def parse_key(payload: dict) -> ProductKey:
    seller = payload.get("seller_id")
    sku = payload.get("sku")
    if not isinstance(seller, str) or not isinstance(sku, str):
        raise ValueError("expected string identifiers")
    return ProductKey(seller.strip(), sku.strip())
```

Annotations communicate a contract to callers and static analysis. At a boundary reading untrusted JSON, actually validate format, length and value range.

## 5. Measure memory cost

When trying slots for many records, create the same number of instances and compare tracemalloc and OS resident memory (RSS). sys.getsizeof for one instance does not include every referenced object or separate dictionary. Consider inheritance, serialization and dynamic attributes, too.

Dataclass reduces boilerplate, but immutability, validation and hash contracts remain explicit design decisions.

### Practice

Create a thousand Job objects, modify labels on one and confirm no other object changes. Attempt to assign ProductKey.sku and catch FrozenInstanceError. Compare hashability of Config and TagConfig; a tuple is hashable only when all of its elements are hashable.

## References

- [Python dataclasses documentation](https://docs.python.org/3/library/dataclasses.html)
- [Python data model: __hash__](https://docs.python.org/3/reference/datamodel.html#object.__hash__)
