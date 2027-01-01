---
layout: single
lang: en
locale: en-US
title: "Specification Pattern: compose and test complex business rules in C#"
excerpt: "Compose small C# predicates using AND, OR and NOT; examine query translation and race conditions."
description: "Compose small C# predicates using AND, OR and NOT; examine query translation and race conditions."
permalink: /en/design-pattern/specification-pattern-business-rules/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:45:00 +0900
---

## Avoid repeating complicated conditions in multiple screens

A purchase request might check price, stock, region and contract terms. If display and order-processing logic implement these checks separately, they may drift apart.

The Specification pattern represents small domain predicates and combines them. Named objects or functions promote reuse and isolated tests.

## 1. C# implementation

```csharp
public sealed record StockItem(string Sku, int Stock, decimal Price);

public sealed class Spec<T>
{
    private readonly Func<T, bool> predicate;
    public Spec(Func<T, bool> predicate) => this.predicate = predicate;

    public bool IsSatisfiedBy(T value) => predicate(value);
    public Spec<T> And(Spec<T> other) =>
        new(value => IsSatisfiedBy(value) && other.IsSatisfiedBy(value));

    public Spec<T> Or(Spec<T> other) =>
        new(value => IsSatisfiedBy(value) || other.IsSatisfiedBy(value));

    public Spec<T> Not() => new(value => !IsSatisfiedBy(value));
}
```

```csharp
var inStock = new Spec<StockItem>(x => x.Stock > 0);
var affordable = new Spec<StockItem>(x => x.Price <= 100m);
var eligible = inStock.And(affordable);

var items = new[]
{
    new StockItem("A", 3, 90m),
    new StockItem("B", 0, 50m),
    new StockItem("C", 1, 120m)
};

var selected = items.Where(eligible.IsSatisfiedBy).ToArray();
if (selected.Length != 1 || selected[0].Sku != "A")
    throw new Exception("rule violated");
```

Individual and combined conditions can both be tested. Pure predicates avoid repeating HTTP calls or database reads on every evaluation.

## 2. Local rules and composite policies

Name methods that build policies: WholesaleEligible(minimumStock, maximumPrice), for example, accepts policy parameters and combines the corresponding predicates. When a rule changes, inspect every use of this policy and add boundary tests.

Func<T,bool> is suitable for in-memory IEnumerable filtering, but is not automatically translatable to an EF Core SQL query. For database evaluation, use an Expression<Func<T,bool>> design and confirm translation by the real database provider. Avoid fetching large tables into memory just to filter them.

## 3. Compare responsibilities

| Pattern | Responsibility |
|---|---|
| Specification | Decide whether an object satisfies policy |
| Strategy | Choose a processing algorithm for one goal |
| State | Change behavior according to internal state |
| Chain of Responsibility | Connect handlers that may process a request |

The reason for a false result can matter. A richer validation result might include a rule ID and context. For a simple one-off filter, extra abstraction may be unnecessary; base the choice on complexity and reuse.

## 4. Cases to test

- Price equal to the maximum.
- Zero or negative stock.
- Logical AND/OR/NOT combinations and short-circuit evaluation.
- Consistent results when querying and processing the same policy.

A condition that passed when queried may fail before execution. Inventory allocation needs a transaction or concurrency-control policy independently of this pattern.

### Practical improvement

Test each predicate independently before testing composition. Inspect generated SQL when using expressions and verify with the actual provider; an in-memory test alone cannot establish translation correctness. Return diagnostic reasons when support staff need to explain why a request was denied.

## References

- [Martin Fowler and Eric Evans: Specifications](https://martinfowler.com/apsupp/spec.pdf)
- [Microsoft Learn: EF Core client and server evaluation](https://learn.microsoft.com/en-us/ef/core/querying/client-eval)
