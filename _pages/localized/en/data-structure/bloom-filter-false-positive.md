---
layout: single
lang: en
locale: en-US
title: "Bloom filters: memory-efficient membership queries and false positives"
excerpt: "Derive approximate false-positive probabilities and measure them with an illustrative Python implementation."
description: "Derive approximate false-positive probabilities and measure them with an illustrative Python implementation."
permalink: /en/data-structure/bloom-filter-false-positive/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:44:13 +0900
last_modified_at: 2027-01-01 12:00:10 +0900
---

## Must we store every key to test whether it is registered?

For fast membership tests in front of a store containing millions of keys, a Bloom filter can help. Instead of storing complete values, it sets multiple hash-selected positions in a fixed-size bit array.

A conventional insertion-only Bloom filter never produces a false negative for an inserted item. A positive result may be false, however, so an exact store is needed for verification.

## 1. Approximate false-positive probability

Assume m bits, k uniform independent hash positions per item, and n inserted items.

```text
P(bit = 0) = (1 - 1/m)^(kn) ≈ exp(-kn/m)
P(false positive) ≈ (1 - exp(-kn/m))^k
k_opt ≈ (m/n) ln 2
```

The approximate bit count for target false-positive probability p is m≈-n ln p/(ln 2)². This assumes ideal uniform and independent hashing; verify the real implementation and workload experimentally.

## 2. Python example

```python
import hashlib
import math

class Bloom:
    def __init__(self, capacity: int, error: float):
        if capacity <= 0 or not 0 < error < 1:
            raise ValueError("invalid configuration")
        self.m = math.ceil(-capacity * math.log(error) / math.log(2)**2)
        self.k = max(1, round(self.m / capacity * math.log(2)))
        self.bits = bytearray((self.m + 7) // 8)

    def positions(self, key: str):
        digest = hashlib.sha256(key.encode("utf-8")).digest()
        a = int.from_bytes(digest[:16], "big")
        b = int.from_bytes(digest[16:], "big") or 1
        for i in range(self.k):
            yield (a + i * b) % self.m

    def add(self, key):
        for pos in self.positions(key):
            self.bits[pos // 8] |= 1 << (pos % 8)

    def maybe_contains(self, key):
        return all(self.bits[p // 8] & (1 << (p % 8))
                   for p in self.positions(key))

bf = Bloom(1000, 0.01)
for i in range(1000):
    bf.add(f"stored-{i}")
assert all(bf.maybe_contains(f"stored-{i}") for i in range(1000))
false_positives = sum(
    bf.maybe_contains(f"other-{i}") for i in range(10000)
)
print("empirical FPR:", false_positives / 10000)
```

This is an educational double-hashing implementation combining two hash values to generate k positions. The target rate is an approximation, not a guarantee that the measured rate is exactly 1%.

## 3. Why is deletion difficult?

Multiple items can share a bit. Clearing that bit when deleting a single item may introduce false negatives for other items. Consider a counting Bloom filter or an exact data structure when deletion is required.

If the insertion count greatly exceeds the designed capacity, most bits become set and false positives increase. Monitor inserted count and occupancy, and plan rebuilding or scaling.

## 4. Practical use and validation

For a large cache, a definite absence can avoid an expensive store lookup; a possible match still needs exact verification. Never grant access or process a payment based solely on a positive Bloom filter result.

Test that inserted keys yield no false negatives and measure the false-positive rate with separate non-inserted keys. Compare memory and hashing costs too.

## References

- [Bloom, Space/time trade-offs in hash coding with allowable errors (1970)](https://doi.org/10.1145/362686.362692)
- [Kirsch and Mitzenmacher, Less Hashing, Same Performance (2006)](https://doi.org/10.1007/11841036_42)
