---
layout: single
lang: en
locale: en-US
title: "Mutable-priority task queues: heap lazy invalidation and compaction"
excerpt: "Implement changing priorities, cancellation and reinsertion using heapq and unique tokens, with bounded stale-entry growth."
description: "Implement changing priorities, cancellation and reinsertion using heapq and unique tokens, with bounded stale-entry growth."
permalink: /en/data-structure/heap-lazy-invalidation-priority-updates/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 14:03:55 +0900
last_modified_at: 2027-01-01 14:03:55 +0900
---

## Why a plain priority queue is not enough for a scheduler

Imagine 100,000 pending batch jobs whose urgency changes when customer requirements change. Sorting the whole list on each modification costs O(n log n); finding and editing a particular job in a heap requires a search and restoration of heap order. A scheduler with arbitrary updates has different requirements from a heap supporting only insertion and removal.

Instead of locating the old entry, insert the new priority and reject obsolete entries when they reach the root. This is lazy invalidation.

## 1. Separate current state from the heap

The root of a min-heap has the smallest priority, but the heap alone cannot establish whether an entry for job A is still current.

- live maps task ID to its current priority and unique token.
- heap stores tuples of priority, token and task ID.
- An update allocates a fresh token, replaces live and pushes the new tuple.
- Cancellation removes the ID from live; its old heap entries become stale.

A monotonically increasing token also breaks ties without comparing task objects. In particular, cancelling and reinserting the same ID with the same priority cannot accidentally revive a stale entry (an ABA problem).

## 2. Runnable example: updates, cancellation and reinsertion

Smaller priority numbers run first. This example uses only Python's standard library and assumes a single thread. Protect concurrent modifications with a lock or a single-consumer design.

~~~python
import heapq
from itertools import count

class TaskQueue:
    def __init__(self):
        self.heap = []
        self.live = {}
        self.seq = count()

    def put(self, task, priority):
        token = next(self.seq)
        self.live[task] = (priority, token)
        heapq.heappush(self.heap, (priority, token, task))
        self._compact()

    def cancel(self, task):
        self.live.pop(task, None)
        self._compact()

    def pop(self):
        while self.heap:
            p, token, task = heapq.heappop(self.heap)
            if self.live.get(task) == (p, token):
                del self.live[task]
                self._compact()
                return task, p
        raise IndexError("empty queue")

    def _compact(self):
        if len(self.heap) > 2 * len(self.live) + 64:
            self.heap = [(p, t, k)
                         for k, (p, t) in self.live.items()]
            heapq.heapify(self.heap)

q = TaskQueue()
q.put("A", 1)
q.put("B", 3)
q.put("A", 5)  # supersedes A at priority 1
q.put("C", 2)
q.cancel("C")
assert q.pop() == ("B", 3)
assert q.pop() == ("A", 5)
q.put("X", 5)
q.cancel("X")
q.put("X", 5)
assert q.pop() == ("X", 5)
try:
    q.pop()
except IndexError:
    print("B -> A; recreated X; empty")
else:
    raise AssertionError("stale entry returned")
~~~

Expected output: B -> A; recreated X; empty. A originally had priority 1 but was changed to 5. C entered at priority 2 and was cancelled. Even if the obsolete A and C are removed from the physical heap first, neither is returned as work.

## 3. Complexity depends on physical heap size

Let N be the number of live jobs and H the number of physical heap entries. Updating normally costs O(log H) and a dictionary lookup averages O(1). If pop discards k stale entries before yielding valid work, that call can cost O((k+1) log H).

Each obsolete entry is removed at most once. Long-run throughput can be good, but the latency of individual pops is not guaranteed. Hundreds of thousands of updates without pops can also grow memory proportional to H.

The example rebuilds from live when H > 2N + 64. Heapify is linear. Rebuilding only after enough obsolete entries have accumulated spreads its cost more effectively than scanning the entire array on every change. The constant 64 is a practical example rather than a universal optimum.

## 4. Compare alternatives

| Design | Strength | Trade-off |
| --- | --- | --- |
| Sort after every change | Easy to implement and inspect | Expensive frequent updates |
| Lazy-invalidating heap | Standard library implementation | Stale entries and latency spikes |
| Indexed heap | Track each ID's position for O(log N) updates | More complex position map |
| Persistent database queue | Survives process exits with proper persistence | Network and transaction overhead |

For strict real-time deadlines, consider the worst-case latency of lazy invalidation. For a tiny queue rarely updated, a sorted list may suffice. This in-memory sample alone does not provide recovery or durable coordination across workers.

## 5. Validate performance empirically

Generate 100,000 insertion, update and cancellation operations with a fixed random seed. Compare every pop against a reference implementation that searches live for the minimum, including token ordering for ties. Vary update ratios between 10%, 50% and 90%; record total runtime, pop p95/p99, maximum H/N and memory separately.

Test many updates followed by a burst of pops, an entirely cancelled queue, reused IDs and equal priorities. An average latency can hide transient reconstruction delays. In production observe live job count, physical heap length and reconstruction frequency separately.

## References

- [Python heapq documentation](https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes)

