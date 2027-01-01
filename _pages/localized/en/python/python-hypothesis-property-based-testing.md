---
layout: single
lang: en
locale: en-US
title: "Property-based testing with Python Hypothesis: discover unexpected inputs"
excerpt: "Combine input generators, invariants and shrinking to discover counterexamples for ordinary Python functions."
description: "Combine input generators, invariants and shrinking to discover counterexamples for ordinary Python functions."
permalink: /en/python/python-hypothesis-property-based-testing/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:11:59 +0900
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Do a few passing examples establish correctness for all inputs?

For sorters, parsers or transformations, representative valid and erroneous examples are useful, but wide input domains contain edge cases developers have not anticipated.

Property-based testing defines invariants and generates diverse inputs for them instead of comparing only predefined examples. Hypothesis provides input strategies and counterexample shrinking.

## 1. Properties of sorted output

```python
# pip install pytest hypothesis
from collections import Counter
from hypothesis import given, strategies as st

def sort_values(a):
    return sorted(a)

@given(st.lists(st.integers(), max_size=100))
def test_sort_properties(a):
    result = sort_values(a)
    assert all(x <= y for x, y in zip(result, result[1:]))
    assert Counter(result) == Counter(a)
    assert sort_values(result) == result
```

The second invariant checks multiplicity. Merely demanding ascending order would allow a defective sort returning an empty list. Combine multiple properties.

## 2. Automatically find counterexamples

This implementation uses set before sorting and loses duplicate elements.

```python
def bad_sort(a):
    return sorted(set(a))

@given(st.lists(st.integers(), max_size=10))
def test_bad_sort(a):
    assert Counter(bad_sort(a)) == Counter(a)
```

For example, [0, 0] fails. Once Hypothesis finds a failing input, it usually tries to shrink it into a smaller example. The first actual example depends on settings. This is a valid counterexample because the contract promises sorting, not deduplication.

## 3. Round-trip testing of reversible transformations

```python
import json

@given(st.dictionaries(st.text(), st.integers(), max_size=20))
def test_json_round_trip(data):
    encoded = json.dumps(data, ensure_ascii=True)
    assert json.loads(encoded) == data
```

Inputs are limited to string keys and integer values supported by JSON. Tuples, datetimes and custom objects require separate encoding contracts.

## 4. Execute and apply

```sh
pytest -q
```

Install pytest and hypothesis first as indicated above. Expect the bad-sort test to fail intentionally; fix or separate it before requiring a green test suite. Identify the actual root cause from the reproduced input and retain a regression test. Randomized testing is not a mathematical proof; bound size and runtime, and use test resources when external state is involved.

Combining explicit examples, boundary cases and property-based tests broadens verification of program invariants.

### Practice

Try an implementation that sorts in the wrong direction or drops negative values; observe which invariant catches it. Add targeted examples for a repeated item, an empty list and an extreme integer. Avoid depending on a specific generated counterexample or ordering of tests.

## References

- [Hypothesis Quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)
- [Hypothesis strategies](https://hypothesis.readthedocs.io/en/latest/reference/strategies.html)
