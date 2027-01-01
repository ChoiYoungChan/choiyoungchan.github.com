---
layout: single
lang: en
locale: en-US
title: "Queues: FIFO, linear arrays, linked lists and ring buffers"
excerpt: "Implement bounded and unbounded queues in C++ and verify empty/full transitions."
description: "Implement bounded and unbounded queues in C++ and verify empty/full transitions."
permalink: /en/data-structure/queue/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-23
last_modified_at: 2027-01-01
---

## What is a queue?
A queue follows first-in, first-out ordering (FIFO), like a waiting line. Enqueue inserts at the rear; dequeue removes at the front; peek observes the front without removal. Direct random access is not part of the queue abstraction.

## 1. Linear array queue
```cpp
#include <array>
#include <optional>
#include <cstddef>

class LinearQueue {
    std::array<int, 100> data{};
    std::size_t front = 0, rear = 0;
public:
    bool enqueue(int value) {
        if (rear == data.size()) return false;
        data[rear++] = value;
        return true;
    }
    std::optional<int> dequeue() {
        if (front == rear) return std::nullopt;
        int result = data[front++];
        if (front == rear) front = rear = 0;
        return result;
    }
};
```
This simple fixed array consumes unused positions from left to right and resets positions when it becomes empty. Once rear reaches capacity, it cannot reuse earlier freed slots until reset (unless elements are shifted). Shifting incurs O(n), so a ring buffer is better for repeated fixed-capacity work.

## 2. Linked-list queue
```cpp
#include <list>
#include <optional>

class LinkedQueue {
    std::list<int> data;
public:
    void enqueue(int value) { data.push_back(value); }
    std::optional<int> dequeue() {
        if (data.empty()) return std::nullopt;
        int result = data.front();
        data.pop_front();
        return result;
    }
};
```
Linked storage grows with items, supports constant-time push_back/pop_front and does not shift data. Node allocations and references add overhead. Available memory still constrains growth.

## 3. Circular array queue
```cpp
#include <array>
#include <optional>
#include <cstddef>
#include <cassert>
#include <iostream>

class RingQueue {
    std::array<int, 3> data{};
    std::size_t front = 0, rear = 0, count = 0;
public:
    bool isFull() const { return count == data.size(); }
    bool isEmpty() const { return count == 0; }
    bool enqueue(int value) {
        if (isFull()) return false;
        data[rear] = value;
        rear = (rear + 1) % data.size();
        ++count;
        return true;
    }
    std::optional<int> dequeue() {
        if (isEmpty()) return std::nullopt;
        int result = data[front];
        front = (front + 1) % data.size();
        --count;
        return result;
    }
};
int main() {
    RingQueue q;
    assert(!q.dequeue());
    assert(q.enqueue(1)); assert(q.enqueue(2)); assert(q.enqueue(3));
    assert(!q.enqueue(4)); // full
    assert(q.dequeue() == 1); assert(q.dequeue() == 2);
    assert(q.enqueue(4)); assert(q.enqueue(5)); // wrap-around
    assert(q.dequeue() == 3); assert(q.dequeue() == 4);
    assert(q.dequeue() == 5); assert(q.isEmpty());
    std::cout << "FIFO verified\n";
}
```
A ring buffer wraps rear and front using modulo capacity. Count uniquely distinguishes full and empty even when front equals rear. The capacity-three example tests overflow, underflow, wrap-around and FIFO. std::optional distinguishes no element from a legitimate value of -1. Each operation takes O(1); memory is bounded. A full buffer cannot accept new values without space or an explicitly chosen drop policy.

## 4. Applications and verification
Queues are used for printer jobs, CPU and OS scheduling, message handling and network packets; priorities and concurrent workers may alter completion order even when admission is FIFO. Define queue capacity and behavior under overload: block/wait, reject, or drop where appropriate. The C++ standard std::queue adaptor is preferable for ordinary use. Test empty/full transitions, repeated wraps and legitimate negative values. For concurrent tasks use thread-safe queues with measured capacity and backpressure.
