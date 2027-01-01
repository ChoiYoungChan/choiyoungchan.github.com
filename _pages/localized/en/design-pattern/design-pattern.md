---
layout: single
lang: en
locale: en-US
title: "Practical software design patterns: a guide to common patterns and trade-offs"
excerpt: "Review Singleton, Prototype, Factory, Abstract Factory, Decorator, Iterator, Observer, MVC, MVP and MVVM."
description: "Review Singleton, Prototype, Factory, Abstract Factory, Decorator, Iterator, Observer, MVC, MVP and MVVM."
permalink: /en/design-pattern/design-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-21
last_modified_at: 2027-01-01 23:00:00 +0900
---

## What is a design pattern?

A design pattern describes a reusable, proven approach to a recurring software-design problem, not ready-made code. Like the principles behind an arch distributing loads in architecture, it guides implementation within a particular context.

## Why use patterns?

- Reuse established design insight instead of repeatedly solving the same structural problem.
- Improve maintainability by clarifying responsibilities.
- Communicate intent with a shared vocabulary: saying Singleton conveys a particular instance-lifetime constraint.
- Improve software quality when a pattern fits its context. It does not guarantee fewer bugs or better performance: measure and test the resulting design.

## Frequently used patterns

### Creational

- [Singleton](/design%20pattern/singleton/): enforce a single instance and provide an access point. Consider scoped dependency injection to avoid hidden global state.
- [Prototype](/design%20pattern/prototype/): create new instances by cloning an existing template. Define deep/shallow copy semantics for owned resources.
- [Factory](/design%20pattern/factory/): encapsulate construction so clients need not know concrete creation steps.
- [Abstract Factory](/design%20pattern/abstract/): create families of compatible products, e.g. matching chairs and tables, without specifying concrete classes.

### Structural

- [Decorator](/design%20pattern/decorator/): add capabilities through wrappers implementing the same interface rather than multiplying inheritance combinations.

### Behavioral

- [Iterator](/design%20pattern/iterator/): traverse a collection without exposing its representation, much like using a bookmark.
- [Observer](/design%20pattern/observer/): establish one-to-many subscription and notification when a subject changes, e.g. UI event updates.

### Presentation architecture

- [MVC](/design%20pattern/mvc/): Model owns domain state, View presents it, Controller interprets input and coordinates changes.
- [MVP](/design%20pattern/mvp/): Presenter mediates between Model and a View interface, commonly replacing direct View-to-Model interactions.
- [MVVM](/design%20pattern/mvvm/): ViewModel exposes presentation state and commands for the View to bind to.

## Select by problem, not terminology

| Change needed | Candidate |
|---|---|
| Add behaviors to a concrete object without changing its implementation | Decorator |
| Create related implementations consistently | Abstract Factory |
| Notify several independent subscribers | Observer |
| Expose collection traversal | Iterator |
| Separate UI state and domain logic | MVC, MVP or MVVM |

Patterns are context-dependent. For each selected pattern write down its intended invariant, dependencies, lifecycle and failure cases. Prefer simple functions or composition when introducing interfaces and extra classes would solve no real problem.
