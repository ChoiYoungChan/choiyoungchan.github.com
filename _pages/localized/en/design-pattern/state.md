---
layout: single
lang: en
locale: en-US
title: "State pattern in C++: model changing behavior with state objects"
excerpt: "Implement a radio state machine without fragile self-deleting objects."
description: "Implement a radio state machine without fragile self-deleting objects."
permalink: /en/design-pattern/state/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-28
last_modified_at: 2027-01-01
---

## What is the State pattern?

State is a behavioral design pattern that delegates operations to objects representing the context's current state. Changing the active state object changes the context's response to requests. A vending machine behaves differently before receiving money, after receiving money and during product delivery.

The context owns or references its current state. A state interface defines the operations or events; concrete states provide behavior and may define transitions.

## Execution and transition table

A client asks the Radio context to turn on, turn off or play. The context dispatches the event to its active state. The state supplies either a replacement state or an indication that it remains active.

| Current state | On | Off | Play |
| --- | --- | --- | --- |
| Off | Switch to On | Stay Off | Reject playback |
| On | Stay On | Switch to Off | Play |

## C++ implementation

```cpp
#include <cassert>
#include <iostream>
#include <memory>

enum class Event { On, Off, Play };

class RadioState {
public:
    virtual ~RadioState() = default;
    // Return a new state, or nullptr to remain in the current state.
    virtual std::unique_ptr<RadioState> Handle(Event event) const = 0;
    virtual bool IsOn() const = 0;
};

class RadioOn final : public RadioState {
public:
    std::unique_ptr<RadioState> Handle(Event event) const override;
    bool IsOn() const override { return true; }
};

class RadioOff final : public RadioState {
public:
    std::unique_ptr<RadioState> Handle(Event event) const override {
        if (event == Event::On) {
            std::cout << "Turning Radio ON\n";
            return std::make_unique<RadioOn>();
        }
        if (event == Event::Off) std::cout << "Radio is already OFF\n";
        else std::cout << "Can't Play. Radio is OFF\n";
        return nullptr;
    }
    bool IsOn() const override { return false; }
};

std::unique_ptr<RadioState> RadioOn::Handle(Event event) const {
    if (event == Event::Off) {
        std::cout << "Turning Radio OFF\n";
        return std::make_unique<RadioOff>();
    }
    if (event == Event::On) std::cout << "Radio is already ON\n";
    else std::cout << "Playing Radio\n";
    return nullptr;
}

class Radio {
    std::unique_ptr<RadioState> state_ = std::make_unique<RadioOff>();
public:
    void Dispatch(Event e) {
        // Replace only after Handle has returned.
        if (auto next = state_->Handle(e)) state_ = std::move(next);
    }
    void On() { Dispatch(Event::On); }
    void Off() { Dispatch(Event::Off); }
    void Play() { Dispatch(Event::Play); }
    bool IsOn() const { return state_->IsOn(); }
};

int main() {
    Radio radio;
    assert(!radio.IsOn());
    radio.On();
    radio.Play();
    radio.Off();
    radio.Play();
    radio.Off();
    radio.On();
    radio.On();
    assert(radio.IsOn());
}
```

The original implementation attempted calls through incompletely defined classes and manually deleted the active state from inside its own method. The revised code defines methods only after the relevant types are known and returns the replacement as unique_ptr. The context swaps it only after Handle returns, giving state objects a clear lifetime.

Expected output: turning on, playing, turning off, refusing playback, already off, turning on, already on. The final assert confirms that the radio is On. All requests occur outside assertions so they still execute in release builds.

## Strengths and tradeoffs

State isolates state-dependent logic, documents transitions and often improves maintainability. New state classes can be added without changing unrelated behavior, but transition definitions and the common interface may still need updates; the Open/Closed Principle is not an unconditional guarantee. Many small state types add complexity. For a simple two- or three-state machine with trivial behavior, an enum and transition function may be clearer.

Game-character modes, connection lifecycle, document editing/read-only modes, and order workflow are common applications. Test every state/event pair, including repeated messages and invalid transitions. In multithreaded programs, ensure state transitions and associated side effects are serialized or synchronized.
