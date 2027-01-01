---
layout: single
lang: en
locale: en-US
title: "CQRS: when and why to separate read and write models"
excerpt: "Examine command and query contracts, projections, eventual consistency and when simple CRUD is preferable."
description: "Examine command and query contracts, projections, eventual consistency and when simple CRUD is preferable."
permalink: /en/design-pattern/cqrs-read-write-models/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:22:32 +0900
last_modified_at: 2027-01-01 22:45:00 +0900
---

## Reading and changing data are different responsibilities

Saving an order requires validating duplicate orders and inventory constraints. A sales dashboard instead needs daily totals and customer status quickly. These workflows can benefit from different structures.

CQRS separates the logical model used to change state (Command) from that used to read state (Query). It does not require two databases or Event Sourcing.

## 1. A single database can still separate models

```text
Command API -> 업무 규칙/검증 -> orders 테이블
Query API   -> 조회 전용 모델 -> orders 및 집계 데이터
```

Python interfaces illustrate the distinction:

```python
class OrderCommands:
    def __init__(self, store):
        self.store = store

    def place(self, order_id: str, amount: int):
        if amount <= 0:
            raise ValueError("positive amount required")
        self.store.insert_order(order_id, amount)

class OrderQueries:
    def __init__(self, read_model):
        self.read_model = read_model

    def daily_summary(self, day: str):
        return self.read_model.find_daily_summary(day)
```

Commands modify state; queries read it. Production services protect duplicate IDs and inventory/status invariants with database constraints and transactions. Do not let a convenient view determine write policies.

## 2. Projection and eventual consistency

If complex reads harm write-table performance, maintain a separate projection suited to reading. For example, consume order-status events to refresh daily summaries.

```text
orders transaction -> durable event/outbox
                     -> projection updater
                     -> daily_summary read model
```

Immediately after an order is created, the view may not yet reflect it. Read-your-writes requirements need a separate approach, such as reading the authoritative model or verifying projection completion.

## 3. Duplicates and recovery

A projection handler must not add an order to totals twice if it receives the same event again. Store event IDs alongside atomic projection updates, or support regeneration from authoritative state.

Network partitions, late arrivals, reordering and schema migrations increase operating effort. Before adding another database, inspect indexes, retrieve only necessary columns and measure aggregate query costs.

## 4. Selection criteria

| Simpler CRUD may fit | CQRS may help |
|---|---|
| Small service | Read/write load or shape differs substantially |
| One model is sufficient | Several denormalized views are necessary |
| Immediate consistency matters | Some reads can tolerate lag |

Measure command throughput, query latency, projection lag, repeated processing and failure recovery. Confirm the pattern actually lowers cost or clarifies development.

### Operational example

For a reporting dashboard, measure the difference between the latest accepted event sequence and the latest applied sequence. Show the report's data timestamp, then verify that a rebuilt projection produces the same totals as the authoritative orders. If immediate correctness is essential for payments or inventory, query the authoritative state.

## References

- [Martin Fowler: CQRS](https://martinfowler.com/bliki/CQRS.html)
- [Azure Architecture Center: CQRS](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs)
