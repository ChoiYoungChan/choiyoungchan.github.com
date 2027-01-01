---
layout: single
lang: en
locale: en-US
title: "LRU cache design: combine a hash map and doubly linked list"
excerpt: "Evict least-recently-used entries, measure hit rates and distinguish TTL from eviction."
description: "Evict least-recently-used entries, measure hit rates and distinguish TTL from eviction."
permalink: /en/data-structure/lru-cache-hashmap-linked-list/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Which cached item should be evicted?
Caches save repeated lookup latency but memory is finite. Least Recently Used (LRU) removes the entry accessed least recently. It works well under temporal locality: recently requested items are likely to be requested again. A sorted array incurs searching and moving costs; a hash map locates a node and a doubly linked list maintains recency, giving average O(1) operations.

## 1. Invariants
Every map key appears exactly once in the list. The left end is least recent and the right end most recent. Successful get and put move the item right; when capacity is exceeded remove the leftmost entry. Python OrderedDict supports these operations.
```python
from collections import OrderedDict

class LRU:
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("positive capacity required")
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            raise KeyError(key)
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)

cache = LRU(2)
cache.put("a", 1)
cache.put("b", 2)
assert cache.get("a") == 1
cache.put("c", 3)
assert list(cache.data) == ["a", "c"]
assert "b" not in cache.data

cache.put("a", 10)
assert list(cache.data) == ["c", "a"]
assert cache.get("a") == 10
```
In a manual implementation, store prev and next with each node, detach the node found by the map and append it at the tail. Sentinel nodes simplify empty-list and endpoint cases.

## 2. Complexity
Average hash lookup and list reordering are O(1), so get and put are average O(1), not guaranteed worst-case constant under arbitrary hash collisions. Node storage is O(capacity), excluding payload sizes. Item-count capacity does not directly limit real memory: a small item and a hundred-megabyte object each count as one.

## 3. Workloads where LRU performs poorly
A capacity-100 cache accessed cyclically over 101 distinct keys repeatedly evicts the next needed key, producing low hit rate. One-time scans can evict frequently accessed data too. Consider LFU or an admission policy. TTL (time to live) is independent: an old frequently accessed value may never be removed by LRU, so freshness requires expiry or invalidation on change.

## 4. Test and operate
Test capacity one, updating an existing key, missing keys, and cached None. Use a sentinel or exception to distinguish cached None from a miss. Both get and put modify ordering; protect the compound operations with a lock or a tested concurrent cache. Coalesce concurrent misses for one key to avoid a stampede. Measure hit rate, bytes retained, eviction count and loader latency instead of relying only on assumed locality.

## References

- [Python collections.OrderedDict](https://docs.python.org/3/library/collections.html#collections.OrderedDict)
- [Python functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache)
