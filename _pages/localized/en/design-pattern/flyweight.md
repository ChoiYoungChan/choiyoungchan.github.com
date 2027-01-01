---
layout: single
lang: en
locale: en-US
title: "Flyweight pattern in C++: share immutable intrinsic state"
excerpt: "Separate reusable internal data from per-instance values and reuse objects with a factory."
description: "Separate reusable internal data from per-instance values and reuse objects with a factory."
permalink: /en/design-pattern/flyweight/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-15
last_modified_at: 2027-01-01
---

## What is the Flyweight pattern?

Flyweight is a structural pattern that reduces memory overhead when many similar logical objects can share part of their state. Think of multiple characters in a document using a common font definition: the definition need not be copied for every position on the page.

Two kinds of state are essential:

- Intrinsic state: reusable by objects with the same key, ideally immutable. A glyph's typeface, size and style can form a shared key.
- Extrinsic state: specific to each client or use and supplied at the point of operation, such as a glyph's position or local drawing options.

Different intrinsic keys can produce different flyweights; they do not all share identical state.

## Participants and workflow

The flyweight interface defines operations using externally supplied data. A concrete flyweight stores reusable internal data. A factory indexes flyweights by their intrinsic key, returning an existing object or constructing it. Clients hold references to flyweights and supply their own extrinsic state. Objects that cannot share state may be implemented separately.

## Character drawing example

```cpp
#include <iostream>
#include <map>
#include <memory>
#include <cassert>

class Character {
public:
    virtual ~Character() = default;
    virtual void Draw(int x, int y) const = 0;
};

class ConcreteCharacter final : public Character {
    const char value_;
public:
    explicit ConcreteCharacter(char value) : value_(value) {}
    void Draw(int x, int y) const override {
        std::cout << "Character: " << value_
                  << " at (" << x << ", " << y << ")\n";
    }
};

class CharacterFactory {
    std::map<char, std::shared_ptr<const Character>> cache_;
public:
    std::shared_ptr<const Character> GetCharacter(char value) {
        auto found = cache_.find(value);
        if (found != cache_.end()) return found->second;
        auto ch = std::make_shared<ConcreteCharacter>(value);
        cache_.emplace(value, ch);
        return ch;
    }
};

int main() {
    CharacterFactory factory;
    auto a1 = factory.GetCharacter('A');
    auto a2 = factory.GetCharacter('A');
    auto b = factory.GetCharacter('B');
    assert(a1 == a2 && a1 != b);
    a1->Draw(10,20);
    a2->Draw(20,20);
    b->Draw(30,20);
}
```

The factory owns a cache of immutable characters. Both requests for A return the same underlying object, while B is separate. The output draws A at (10,20), A at (20,20), and B at (30,20). std::shared_ptr<const Character> makes the lifetime contract and read-only shared object explicit; unlike the original manual pointer cache, copying the factory does not cause two independent owners to delete the same object. A unique_ptr cache plus borrowed references would also work when the factory is guaranteed to outlive clients.

## Benefits and costs

Sharing large common data across thousands of items may save storage and allocation costs. Costs include lookup, shared ownership, cache retention, key creation and greater architectural complexity. Sharing mutable state can create surprising cross-client changes; use immutable definitions where possible. A growing key set may require cache eviction or weak_ptr entries. Synchronize the factory if clients call it concurrently.

## Use cases and measurement

Text editors can share glyph descriptions, games share tree/grass mesh and material assets, and character editors reuse clothing or accessory definitions. Per-instance transforms and colors remain separate. Estimate memory as N × per-instance bytes plus K × shared-state bytes, where N is instance count and K unique keys, then include handles and map overhead. Compare this with N copies of both kinds of state. Verify same-key identity, distinct-key differences, different positions and usable object lifetime.
