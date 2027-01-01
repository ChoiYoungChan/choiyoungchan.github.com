---
layout: single
lang: en
locale: en-US
title: "How to validate AI-generated code: a practical Git diff and unit testing guide"
excerpt: "Verify changes using Git diffs, regression reproduction, boundary tests and actual execution rather than AI completion messages."
description: "Verify changes using Git diffs, regression reproduction, boundary tests and actual execution rather than AI completion messages."
permalink: /en/ai/ai-coding-git-diff-test/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## A code change does not prove the bug is fixed

AI coding tools can produce dozens of lines in seconds. Yet a narrowly scoped repair may inadvertently change unrelated files or break working behavior. Imagine fixing negative quantities in an inventory system: blocking legitimate orders that leave exactly zero stock is another bug.

The key is to inspect scope, reproduce failure, test normal and boundary inputs, and verify the real entry point. Neither a completion message nor number of changed lines proves correctness.

## 1. Record the baseline

```bash
git status --short
git rev-parse --short HEAD
```

The commands report modified/untracked files and current commit. Note any unfinished changes so the assistant does not overwrite them. Use a concrete requirement:

```text
Goal: Reject order quantities <= 0.
Scope: inventory.py and related unit tests.
Preserve: Orders matching available stock must succeed.
Verify: Negative, zero, valid, and excess quantities.
```

## 2. Inspect actual changes with Git diff

| Command | What it checks |
| --- | --- |
| git status --short | Modified, added, deleted, untracked files |
| git diff --stat | Unstaged file list and change size |
| git diff -- inventory.py | Specific unstaged changes |
| git diff --cached | Staged changes |
| git diff --check | Unstaged whitespace errors |

git diff alone omits untracked and staged files, so use status and cached diff too. Whitespace checks are not business-logic or security tests.

## 3. Reproduce and repair (Python)

Before: inventory.py

```python
def reserve_stock(available: int, quantity: int) -> int:
    if quantity > available:
        raise ValueError("Insufficient stock")
    return available - quantity
```

```python
print(reserve_stock(10, -3))  # 13
```

The negative order increases stock from 10 to 13, reproducing the defect.

After: inventory.py

```python
def reserve_stock(available: int, quantity: int) -> int:
    if available < 0:
        raise ValueError("Invalid stock")
    if quantity <= 0:
        raise ValueError("Invalid quantity")
    if quantity > available:
        raise ValueError("Insufficient stock")
    return available - quantity
```

This example assumes integer inputs. For external API data, validate types and input formats at the API boundary as well.

## 4. Test success, boundaries and invalid cases

Test both corrected cases and behavior that must remain intact. Save this as test_inventory.py.

```python
import unittest
from inventory import reserve_stock


class ReserveStockTests(unittest.TestCase):
    def test_normal_order(self):
        self.assertEqual(reserve_stock(10, 3), 7)

    def test_exact_stock(self):
        self.assertEqual(reserve_stock(10, 10), 0)

    def test_invalid_quantity(self):
        for quantity in (0, -3):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    reserve_stock(10, quantity)

    def test_insufficient_stock(self):
        with self.assertRaises(ValueError):
            reserve_stock(2, 3)

    def test_invalid_stock(self):
        with self.assertRaises(ValueError):
            reserve_stock(-1, 1)


if __name__ == "__main__":
    unittest.main()
```

Run from the directory containing both files:

```bash
python -m unittest -v test_inventory
```

Five tests should pass; the subtests exercise six different inputs.

| Stock, quantity | Expected |
| --- | --- |
| (10,3) | 7 |
| (10,10) | 0 |
| (10,0) | ValueError |
| (10,-3) | ValueError |
| (2,3) | ValueError |
| (-1,1) | ValueError |

Against the old implementation, some invalid-quantity cases fail. A regression test that fails before the change and passes afterward detects future reintroductions. For database-backed and concurrent ordering, also test atomic decrement, transaction isolation and repeat request handling with the actual persistence layer.

## 5. Separate passing tests from actual operation

Unit tests verify individual functions, integration tests verify interaction between components such as API and DB, and end-to-end tests start at the real user-facing entry point. A passing inventory function cannot fix callers using an outdated endpoint or an environment still running an older deployment.

Before committing:

- [ ] Only intended files changed.
- [ ] Regression test reproduces the original bug.
- [ ] Valid and boundary inputs remain valid.
- [ ] Real entry point shows the intended result.
- [ ] No keys, private information or temporary files are included.

Stage only the intended changes:

```bash
git add inventory.py test_inventory.py
git diff --cached --stat
git diff --cached --check
git commit -m "Fix stock reservation quantity validation"
```

For a graphical approach, see [GitHub Desktop guide](/git/github-desktop/).

## Key takeaway

Check the problem first, repair only necessary parts, and compare actual inputs and outputs. Watch for inappropriate broad refactors or edited requirements that make tests easier to pass. The coverage of important behavior is more valuable than raw test count.

## References
- [Git documentation: git status](https://git-scm.com/docs/git-status)
- [Git documentation: git diff](https://git-scm.com/docs/git-diff)
- [Python documentation: unittest](https://docs.python.org/3/library/unittest.html)
