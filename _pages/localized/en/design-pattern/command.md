---
layout: single
lang: en
locale: en-US
title: "Command pattern in C++: separate requests, invokers and receivers"
excerpt: "Encapsulate work as objects and manage command ownership and execution ordering."
description: "Encapsulate work as objects and manage command ownership and execution ordering."
permalink: /en/design-pattern/command/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-15
last_modified_at: 2027-01-01
---

## What is the Command pattern?

Command is a behavioral pattern that encapsulates an operation request as an object. It separates the invoker that triggers it from the receiver that does the work. A restaurant analogy is a waiter handing an order to the kitchen: the waiter forwards the order without needing to know the recipe.

## Participants and execution

| Participant | Role |
| --- | --- |
| Command | Execution interface |
| Concrete command | Captures a receiver and any request parameters |
| Receiver | Performs the actual operation |
| Invoker | Triggers Command::Execute without depending on the concrete receiver |
| Client | Constructs and connects the receiver and command |

The client creates a concrete command, supplies it to the invoker and triggers execution. Each concrete implementation calls its receiver.

## Example: remote control

```cpp
#include <iostream>
#include <memory>
#include <vector>

class Command {
public:
    virtual ~Command() = default;
    virtual void Execute() = 0;
};

class Light {
public:
    void TurnOn() { std::cout << "Light is ON\n"; }
    void TurnOff() { std::cout << "Light is OFF\n"; }
};

class TurnOnCommand final : public Command {
    Light& light_;
public:
    explicit TurnOnCommand(Light& light) : light_(light) {}
    void Execute() override { light_.TurnOn(); }
};

class TurnOffCommand final : public Command {
    Light& light_;
public:
    explicit TurnOffCommand(Light& light) : light_(light) {}
    void Execute() override { light_.TurnOff(); }
};

class RemoteControl {
    std::vector<std::unique_ptr<Command>> commands_;
public:
    void SetCommand(std::unique_ptr<Command> cmd) {
        if (cmd) commands_.push_back(std::move(cmd));
    }
    void PressButton() {
        for (const auto& cmd : commands_) cmd->Execute();
    }
};

int main() {
    Light light;
    RemoteControl remote;
    remote.SetCommand(std::make_unique<TurnOnCommand>(light));
    remote.SetCommand(std::make_unique<TurnOffCommand>(light));
    remote.PressButton();
}
```

The invoker holds unique_ptr owners in a vector; each command borrows a Light reference. The receiver outlives the remote in main. Explicit ownership replaces the original raw owning pointer vector, avoiding accidental double deletion. PressButton processes all registered commands, and prints:

    Light is ON
    Light is OFF

This is a registered action list; repeated button presses run the same commands again. If commands need one-time execution or removal, implement a consumed queue instead.

## Advantages, limits and applications

Commands make invokers less coupled to receivers, allow delayed scheduling, composition of multiple requests, logging, and sometimes undo/redo. Undo requires an explicit inverse operation or saved prior state; the command wrapper does not automatically supply it. Redo, failures, idempotency and external irreversible effects likewise need their own contracts. Many command classes increase implementation complexity; a small homogeneous command set may use lambdas or a typed function object.

Typical applications include menus, GUI buttons, game input and editor history. Test commands with a fake receiver to validate the exact calls and ordering. For queued or asynchronous execution, ensure receivers remain alive, account for cancellation and define whether retries may duplicate effects.
