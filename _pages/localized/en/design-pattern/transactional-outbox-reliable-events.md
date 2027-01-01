---
layout: single
lang: en
locale: en-US
title: "Transactional Outbox: keep database commits and event publication consistent"
excerpt: "Use atomic outbox writes, relay retries and idempotent consumers to handle failure and at-least-once delivery."
description: "Use atomic outbox writes, relay retries and idempotent consumers to handle failure and at-least-once delivery."
permalink: /en/design-pattern/transactional-outbox-reliable-events/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:45:00 +0900
---

## What if an order is saved but its event is never published?

Imagine that an order service commits an order and publishes OrderCreated to a message broker. Independent operations leave a failure window:

- Commit succeeds; publication fails: the order exists but follow-up work never starts.
- Publication succeeds; commit fails: a consumer may process an event for an order that does not exist.

Transactional Outbox stores domain data and the event to publish in a single database transaction. A separate relay communicates with the broker.

## 1. Data model and atomic write

```sql
CREATE TABLE orders (
    id TEXT PRIMARY KEY,
    amount INTEGER NOT NULL
);

CREATE TABLE outbox (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    payload TEXT NOT NULL,
    published_at TIMESTAMP NULL
);
```

Write both records in the same transaction:

```sql
BEGIN;

INSERT INTO orders(id, amount) VALUES ('o-001', 25000);
INSERT INTO outbox(event_id, event_type, aggregate_id, payload)
VALUES ('e-001', 'OrderCreated', 'o-001', '{"amount":25000}');

COMMIT;
```

Production code must bind parameters and define unique keys so repeating the same business request does not create another order.

## 2. Relay failure scenarios

The publisher reads unpublished rows, sends events, and updates published_at after acknowledgment.

It can crash after the broker accepts the event but before the update. The next run could publish the same event_id again. Outbox does not automatically guarantee exactly-once processing.

For multiple relays, claim work through row locking or a claim/lease strategy suited to the DB. PostgreSQL supports SELECT FOR UPDATE SKIP LOCKED. Do not hold large transactions throughout long network calls; if using leases, specify their expiration and recovery behavior.

## 3. Prevent duplicate consumer effects

A consumer can store processed event IDs under a unique key.

```sql
CREATE TABLE processed_events (
    event_id TEXT PRIMARY KEY
);
```

In PostgreSQL, INSERT INTO processed_events ... ON CONFLICT DO NOTHING RETURNING event_id determines whether the event is new. Only update business state when insertion succeeds, within the same transaction. A failed business update rolls back the processed marker and permits retry.

For side effects outside that database (payment calls or email), use the recipient's idempotency key or a separate durable state machine.

## 4. Verification scenarios

| Failure location | Expected result |
|---|---|
| Exception immediately after order insertion | Neither order nor outbox exists |
| Crash after commit, before relay | Outbox remains and is processed on restart |
| Broker accepted; marker update fails | Same event_id can be retried |
| Consumer business update fails | Both marker and state roll back |

Inject failures and check records and event IDs. Observe retry count, age of the oldest unpublished event, consumer lag and duplicate deliveries. Specify retention and cleanup.

## 5. When to use it

This is useful when domain changes must reach another service or broker and missing an event is costly. A single database's CRUD application may need only regular transactions. If per-aggregate ordering matters, define sequence or broker partition policy.

### Operational checklist

Add an index suitable for the unpublished-row query, validate retry behavior under competing relay workers, and verify repeated events never duplicate monetary or inventory mutations. Separate broker acceptance from consumer completion in metrics.

## References

- [AWS Prescriptive Guidance: Transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
- [PostgreSQL SELECT and SKIP LOCKED](https://www.postgresql.org/docs/current/sql-select.html)
