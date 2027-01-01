---
layout: single
lang: en
locale: en-US
title: "Python sqlite3 transactions and rollback: keep related changes atomic"
excerpt: "Use SQLite and explicit transactions to prevent partial order and inventory changes."
description: "Use SQLite and explicit transactions to prevent partial order and inventory changes."
permalink: /en/python/python-sqlite3-transaction-rollback/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:46:00 +0900
---

## What if stock is reduced but no order is saved?

Suppose an order management program updates inventory and then inserts the order. If the database fails during the insert after the inventory update, the two tables become inconsistent. Related SQL changes must belong to one unit.

A transaction groups multiple database operations: commit all successful changes or roll them back. SQLite and Python's standard sqlite3 module suffice to practice.

## 1. Set up a sample database

No external package is required; use Python 3.12 or later. The :memory: argument creates a temporary database, and autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL with isolation_level=None lets this example issue SQL BEGIN, COMMIT and ROLLBACK explicitly.

```python
import sqlite3

conn = sqlite3.connect(
    ":memory:",
    autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL,
    isolation_level=None,
)
conn.execute("CREATE TABLE inventory (id INTEGER PRIMARY KEY, qty INTEGER CHECK(qty >= 0))")
conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, qty INTEGER CHECK(qty > 0))")
conn.execute("INSERT INTO inventory VALUES (1, 10)")
```

Initial stock is 10. Order IDs are primary keys, so inserting a duplicate ID raises an integrity error.

## 2. Write the transaction

Add this to the same file.

```python
def place_order(order_id, quantity):
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("Invalid quantity")

    conn.execute("BEGIN IMMEDIATE")
    try:
        cur = conn.execute(
            "UPDATE inventory SET qty = qty - ? WHERE id = 1 AND qty >= ?",
            (quantity, quantity),
        )
        if cur.rowcount != 1:
            raise ValueError("Insufficient stock")

        conn.execute(
            "INSERT INTO orders (id, qty) VALUES (?, ?)",
            (order_id, quantity),
        )
        conn.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
```

The UPDATE condition allows stock reduction only when enough inventory exists. If no matching row exists, raise an exception. Commit only after the order INSERT also succeeds. Bind parameters with ? instead of concatenating values into SQL.

## 3. Observe successful and failing results

```python
def show_state():
    qty = conn.execute("SELECT qty FROM inventory WHERE id = 1").fetchone()[0]
    count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    print(f"Stock: {qty}, Orders: {count}")

try:
    place_order(100, 3)
    show_state()
    try:
        place_order(100, 2)  # Existing order ID
    except sqlite3.IntegrityError:
        print("Duplicate order failed, rolled back")
    show_state()
finally:
    conn.close()
```

Save as transaction_demo.py and run python transaction_demo.py.

```text
Stock: 7, Orders: 1
Duplicate order failed, rolled back
Stock: 7, Orders: 1
```

The second attempt reduces stock by two and then hits the duplicate order constraint. Because the transaction rolls back, inventory remains seven and order count remains one.

## 4. Production considerations

SQLite limits simultaneous write transactions. Long writes can make other writers wait or fail. Keep mutation work short and avoid slow external HTTP calls within a transaction. BEGIN IMMEDIATE attempts to acquire a write lock at the start. Real file databases also require appropriate timeout and lock conflict handling.

Transaction settings and defaults differ between Python releases. This example uses explicit SQL control without mixing automatic transaction modes. DB rollback cannot undo a payment or file transfer already completed by an external API; use separate retry and idempotency strategies.

### Test additional cases

Check quantity zero, insufficient stock and duplicate IDs independently. Test contention using two connections to a temporary file DB and verify that the timeout path does not leave an open transaction. Choose and document the desired busy timeout for production.

## References

- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html)
- [SQLite Transaction](https://www.sqlite.org/lang_transaction.html)
