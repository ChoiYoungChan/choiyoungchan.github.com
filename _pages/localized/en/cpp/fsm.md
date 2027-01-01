---
layout: single
lang: en
locale: en-US
title: "Finite State Machines in C++: states, events and transitions"
excerpt: "Model event-driven behavior with explicit transition rules and a door-state example."
description: "Model event-driven behavior with explicit transition rules and a door-state example."
permalink: /en/cpp/fsm/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-03
last_modified_at: 2027-01-01
---

## What is an FSM?

A finite state machine models behavior using a finite set of states and transitions. At any given time the machine is in one defined state; an input event can move it to another according to its transition rule. A traffic signal illustrates repeated red, green and yellow states. FSM is a modeling approach rather than a specific design pattern; the object-oriented State pattern is one implementation option.

## Components and operation

A state describes the current mode, such as idle, walking or jumping. Events (input, time elapsed, completion) trigger transitions. The initial state defines startup; an optional final state can represent completion. Starting at the initial state, receive an event, consult the transition rule, perform the transition and associated behavior, then repeat.

Diagrams show states as nodes and transitions as arrows; transition tables enumerate state/event combinations explicitly. Both aid systematic testing.

## Door transition table

| State | Accepted event | Next state |
| --- | --- | --- |
| CLOSED | OPEN_BUTTON_PRESSED | OPENING |
| OPENING | FULLY_OPENED | OPEN |
| OPEN | CLOSE_BUTTON_PRESSED | CLOSING |
| CLOSING | FULLY_CLOSED | CLOSED |

The demonstration ignores other events. Production machinery needs domain-specific fault and interlock states; this is an abstract software model, not a physical controller.

```C++
#include <iostream>

enum class DoorState {
    CLOSED,
    OPEN,
    OPENING,
    CLOSING
};

enum class DoorEvent {
    OPEN_BUTTON_PRESSED,
    CLOSE_BUTTON_PRESSED,
    FULLY_OPENED,
    FULLY_CLOSED
};

void HandleEvent(DoorState& currentState, DoorEvent event) {
    switch (currentState) {
        case DoorState::CLOSED:
            if (event == DoorEvent::OPEN_BUTTON_PRESSED) {
                std::cout << "Opening the door..." << std::endl;
                currentState = DoorState::OPENING;
            }
            break;
        case DoorState::OPEN:
            if (event == DoorEvent::CLOSE_BUTTON_PRESSED) {
                std::cout << "Closing the door..." << std::endl;
                currentState = DoorState::CLOSING;
            }
            break;
        case DoorState::OPENING:
            if (event == DoorEvent::FULLY_OPENED) {
                std::cout << "Door is fully opened." << std::endl;
                currentState = DoorState::OPEN;
            }
            break;
        case DoorState::CLOSING:
            if (event == DoorEvent::FULLY_CLOSED) {
                std::cout << "Door is fully closed." << std::endl;
                currentState = DoorState::CLOSED;
            }
            break;
    }
}

int main() {
    DoorState currentState = DoorState::CLOSED;

    HandleEvent(currentState, DoorEvent::OPEN_BUTTON_PRESSED);
    HandleEvent(currentState, DoorEvent::FULLY_OPENED);
    HandleEvent(currentState, DoorEvent::CLOSE_BUTTON_PRESSED);
    HandleEvent(currentState, DoorEvent::FULLY_CLOSED);

    return 0;
}
```

Expected output indicates opening, fully opened, closing and fully closed in that order. The final state is CLOSED. Tests should cover all allowed transitions, ignored events, repeated events and any terminal/fault policy.

## Benefits, limits and applications

Explicit states make behavior easier to design, implement, verify and test. If states multiply combinatorially, consider hierarchical states or an alternative model. FSMs are common for game AI behavior, lexical analysis, network protocols and simple event-driven systems. General context-free syntax parsing may require a stack or more powerful model, so do not equate all compiler parsing with finite automata.
