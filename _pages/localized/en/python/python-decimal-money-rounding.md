---
layout: single
lang: en
locale: en-US
title: "Python Decimal for accurate monetary calculations and rounding policies"
excerpt: "Practice decimal conversion, quantize, rounding rules and monetary unit tests."
description: "Practice decimal conversion, quantize, rounding rules and monetary unit tests."
permalink: /en/python/python-decimal-money-rounding/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 20:11:47 +0900
---

## When 0.1 + 0.2 is not the expected value

Binary floating-point cannot represent many decimal fractions exactly. Small errors may be handled by tolerances in sensor or scientific calculations, but money needs explicit units and rounding policies.

```python
print(0.1 + 0.2)  # Typical Python float result: 0.30000000000000004
from decimal import Decimal

assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
```

Decimal represents decimal values. Decimal(0.1) converts a value already approximated by binary floating-point, so it may differ from Decimal("0.1"). Convert external monetary data from strings or integer minor units.

## 1. Specify rounding rules

```python
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

cent = Decimal("0.01")
x = Decimal("2.345")
assert x.quantize(cent, rounding=ROUND_HALF_UP) == Decimal("2.35")
assert x.quantize(cent, rounding=ROUND_HALF_EVEN) == Decimal("2.34")
```

ROUND_HALF_UP rounds exact midpoints away from zero. ROUND_HALF_EVEN rounds to the nearest even final digit at a tie. Apply the approach compatible with commercial terms and applicable tax rules.

## 2. Combine unit prices with quantities

In a hypothetical price example, multiply unit price by quantity and round the final amount to two decimal places.

```python
from decimal import Decimal, ROUND_HALF_UP

def line_total(price: str, quantity: int) -> Decimal:
    amount = Decimal(price)
    if not amount.is_finite() or amount < 0:
        raise ValueError("invalid amount")
    if type(quantity) is not int or quantity < 0:
        raise ValueError("invalid quantity")
    return (amount * quantity).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

assert line_total("12.345", 2) == Decimal("24.69")
assert line_total("0.005", 1) == Decimal("0.01")
```

Summing individually rounded amounts can differ from summing unrounded amounts and rounding once. Two 0.005 amounts round individually to a sum of 0.02, while rounding their combined amount gives 0.01. Decide the order in business requirements.

Decimal operations can also round according to the context's significant-digit precision. Arbitrarily long values and all divisions are not necessarily exact.

## 3. Check at the JSON boundary

```python
import json
from decimal import Decimal

obj = json.loads('{"price": 12.345}', parse_float=Decimal)
assert obj["price"] == Decimal("12.345")
```

When an external API specifies integer minor units or monetary strings, prefer that contract. Not all currencies use two decimal places.

## 4. Test cases

- Zero price, smallest allowed value, zero quantity, maximum value and invalid input.
- Exact halfway cases and negative rounding if refunds are supported.
- Order of discounts, taxes and shipping.
- Whether item and order totals follow the agreed accounting policy.
- Whether saved and reloaded currency and amounts remain identical.

Decimal addresses representation and arithmetic. Document separately which currency units to charge and when to round as domain rules.

## References

- [Python decimal documentation](https://docs.python.org/3/library/decimal.html)
- [Python JSON: parse_float](https://docs.python.org/3/library/json.html)
