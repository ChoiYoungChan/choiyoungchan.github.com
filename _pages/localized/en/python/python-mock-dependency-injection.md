---
layout: single
lang: en
locale: en-US
title: "Unit testing Python without external APIs using unittest.mock and dependency injection"
excerpt: "Verify normal responses, invalid fees, timeouts and method calls using a reproducible Python test suite."
description: "Verify normal responses, invalid fees, timeouts and method calls using a reproducible Python test suite."
permalink: /en/python/python-mock-dependency-injection/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:46:00 +0900
---

## Must every test connect to an external API?

When implementing shipping quotes, exchange rates or payment status, test outcomes may depend on server availability and network conditions. Often the real objective is to check that application logic interprets external results correctly, not to test the remote server. A Mock replaces an external call; dependency injection passes the needed object into a function rather than constructing it inside. Together they make failures reproducible without the service.

## 1. Build an independently testable function

The function adds a shipping fee to an order subtotal. It calls quote() with a postal code; validation and calculation are separate from the actual API.

**order.py**

```python
def total_price(subtotal: int, postal_code: str, shipping) -> int:
    if subtotal < 0:
        raise ValueError("Invalid subtotal")
    if not postal_code:
        raise ValueError("Postal code required")

    fee = shipping.quote(postal_code)
    if type(fee) is not int or fee < 0:
        raise ValueError("Invalid shipping fee")
    return subtotal + fee
```

The caller injects shipping. Production supplies the real implementation and tests a Mock. Amounts use integer Korean won in this example.

## 2. Mock return values and call records

**test_order.py**

```python
import unittest
from unittest.mock import Mock
from order import total_price


class OrderTest(unittest.TestCase):
    def test_shipping_quote(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.return_value = 3000
        self.assertEqual(total_price(12000, "12345", shipping), 15000)
        shipping.quote.assert_called_once_with("12345")

    def test_invalid_subtotal(self):
        shipping = Mock(spec_set=["quote"])
        with self.assertRaises(ValueError):
            total_price(-1, "12345", shipping)
        shipping.quote.assert_not_called()

    def test_external_timeout(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.side_effect = TimeoutError("API timeout")
        with self.assertRaises(TimeoutError):
            total_price(12000, "12345", shipping)

    def test_invalid_fee(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.return_value = -100
        with self.assertRaises(ValueError):
            total_price(12000, "12345", shipping)


if __name__ == "__main__":
    unittest.main()
```

Save both files in the same directory and run:

```bash
python -m unittest -v test_order
```

Expected: four tests pass (OK) without a network connection. The first test checks the amount and postal code passed to the dependency. An invalid subtotal must make no external call. side_effect reproduces an API timeout without waiting for a live outage.

## 3. Useful Mock features

| Option / method | Purpose |
|---|---|
| return_value | Return a configured value |
| side_effect | Raise an exception or control the result using a function |
| spec_set | Restrict attributes and methods |
| assert_called_once_with | Check one call with exact arguments |
| assert_not_called | Check no calls occurred |

patch() can replace an external function already in use. Patch where the name is looked up, not necessarily its original definition. Excessive mocking of internal details can break tests during valid refactoring. Prefer explicit dependencies and assertions on outcomes and material calls.

## 4. What mocks do not prove

These tests establish business behavior for successful and failing values and call conditions. They do not prove API availability. Use separate integration tests for request format, authentication and network timing.

### Extend the exercise

Add boundary tests for an empty postal code, zero subtotal and a boolean fee. The explicit type comparison rejects bool even though it is a subclass of int. Keep production API credentials outside unit-test fixtures. If a contract changes, update both the interface test and integration test.

## References

- [Python unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [Python unittest](https://docs.python.org/3/library/unittest.html)
- [Git diff and practical unit testing](/ai/ai-coding-git-diff-test/)
