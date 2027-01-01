---
layout: single
lang: en
locale: en-US
title: "Component pattern in C++: compose reusable entity behavior"
excerpt: "Build entities from independent transform and physics components instead of rigid inheritance."
description: "Build entities from independent transform and physics components instead of rigid inheritance."
permalink: /en/design-pattern/component-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-02-15
last_modified_at: 2027-01-01
---

## What is the Component pattern?

The Component pattern builds objects by composing smaller modules rather than creating a rigid inheritance hierarchy for every possible capability combination. It is common in game engines such as Unity's GameObject + Component and Unreal Engine's Actor + Component, but applies widely in modular software.

Separating responsibilities reduces coupling, enables new combinations of behavior, and allows components to be reused across entity types. It encourages the single-responsibility principle when each component owns a clear concern.

## Participants and design

- Entity: identifies an individual object such as a player, enemy or projectile and holds associated components.
- Component: a focused data or behavior module, such as Transform, Physics or Render.
- Component manager/system: when needed, updates or queries components of a particular kind across entities.

Composition is more flexible than requiring a hierarchy for every combination. Independent components can still have dependencies (physics may need a transform, rendering may need both); design those dependencies explicitly rather than assuming isolation.

## C++ example

```cpp
#include <iostream>
#include <memory>
#include <vector>

class Component {
public:
    virtual ~Component() = default;
    virtual void Update() = 0;
};

class TransformComponent final : public Component {
    float x_, y_;
public:
    TransformComponent(float x = 0, float y = 0) : x_(x), y_(y) {}
    void Update() override {
        std::cout << "Transform update: (" << x_ << ", " << y_ << ")\n";
    }
};

class PhysicsComponent final : public Component {
    float velocity_;
public:
    explicit PhysicsComponent(float velocity = 0) : velocity_(velocity) {}
    void Update() override {
        std::cout << "Physics update: velocity " << velocity_ << '\n';
    }
};

class Entity {
    std::vector<std::unique_ptr<Component>> components_;
public:
    void AddComponent(std::unique_ptr<Component> component) {
        if (component) components_.push_back(std::move(component));
    }

    void Update() {
        for (auto& component : components_) component->Update();
    }
};

int main() {
    Entity player;
    player.AddComponent(std::make_unique<TransformComponent>(10,20));
    player.AddComponent(std::make_unique<PhysicsComponent>(5));
    player.Update();
}
```

The player owns two components and delegates Update to them in insertion order. Expected output:

    Transform update: (10, 20)
    Physics update: velocity 5

The example uses exclusive ownership because each entity holds its own stateful component instances. The same component class is reusable, but sharing one mutable PhysicsComponent instance between two players would accidentally tie their state together. Use shared ownership only when that is an intended contract. A component manager is not necessary for this small example.

## Benefits and limitations

Composition supports flexibility, extension, reuse and clear responsibilities. Costs include dependency and lifecycle management, memory overhead from multiple objects, virtual dispatch and runtime lookups. For thousands of entities, an entity-component-system architecture can store plain component data by type and batch updates, improving locality; that is distinct from every object-oriented component design.

Component models are useful in game objects, UI widgets, IoT sensors and data processing pipelines. Define initialization, removal and update order; defer structural changes until a safe point if they would invalidate the current iteration. Test components in isolation, entity combinations, dependency absence and dynamic removal.
