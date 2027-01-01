---
layout: single
lang: en
locale: en-US
title: "Python functools.lru_cache: reduce repeated computation and invalidate cached results"
excerpt: "Understand bounded LRU caching, cache_info, invalidation, and multithreading pitfalls in Python."
description: "Understand bounded LRU caching, cache_info, invalidation, and multithreading pitfalls in Python."
permalink: /en/python/python-lru-cache-invalidation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01 10:46:41 +0900
---

## When the same computation keeps repeating

A pure function that returns the same output for the same input, such as a product-code calculation, can benefit from avoiding repeated work. But blindly caching functions whose results depend on changing files or database records can return outdated data.

## 1. Observe a small cache

```python
from functools import lru_cache

@lru_cache(maxsize=2)
def tax(price: int, rate: int) -> int:
    return price * rate // 100

assert tax(1000, 10) == 100
assert tax(1000, 10) == 100
tax(2000, 10)
tax(3000, 10)
info = tax.cache_info()
assert (info.hits, info.misses, info.currsize) == (1, 3, 2)
tax(1000, 10)  # The oldest entry was evicted: cache miss
assert tax.cache_info().misses == 4
tax.cache_clear()
assert tax.cache_info().currsize == 0
```

Run this example in Python 3 without installing dependencies. The cache holds at most two entries. When it runs out of space, it evicts the least recently used entry.

## 2. Include changing conditions in the cache key

If external configuration changes the result, for example a versioned tax-rate table, include the version in the key or call cache_clear() when the configuration changes. Arguments must be hashable; a mutable list cannot be passed directly as a cached argument.

Cache size matters on servers. With maxsize=None, storage is unbounded, so memory use may grow when request keys keep changing.

## 3. When caching is the wrong choice

- Current time or random-number functions: each call should produce an independent result.
- User-specific permissions: sharing results with the wrong user or permission key can expose data.
- Async functions: caching a coroutine object is not the same as caching its completed result.
- Multiple processes: lru_cache lives within each process, not in a shared cache.

The cache structure is thread-safe, but concurrent first calls with the same key may still compute the function more than once. Do not use this decorator as an idempotency guarantee for payments or external side effects.

## References

- [Python documentation: functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache)
- [LRU data structure (Korean)](/data-structure/lru-cache-hashmap-linked-list/)

