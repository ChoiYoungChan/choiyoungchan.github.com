---
title: "[C++] std::atomic 메모리 순서: relaxed와 acquire-release를 구분하는 실습"
excerpt: "원자적 연산, happens-before, release/acquire 메시지 전달을 C++ 메모리 모델 예제로 정리합니다."
categories:
  - Cpp
tags:
  - C++
  - Atomic
  - Memory Ordering
  - Concurrency
  - Thread
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2026-12-31
permalink: /cpp/cpp-atomic-memory-order-acquire-release/
---

## Atomic 변수를 사용하면 모든 공유 데이터가 안전할까?

멀티스레드 프로그램에서 공유 자료의 동시 읽기와 쓰기는 C++ 메모리 모델의 동기화 규칙을 따라야 한다. atomic 타입을 사용하면 해당 atomic 객체에 대한 연산은 원자적이지만, 다른 일반 변수에 대한 동기화가 늘 자동 제공되는 것은 아니다.

std::memory_order는 연산의 순서 보장 정도를 표현한다. 각 선택이 요구하는 불변식을 이해해야 한다.

## 1. 독립적인 통계 카운터에는 relaxed

```cpp
#include <atomic>
#include <cassert>
#include <thread>

int main() {
    std::atomic<int> count{0};
    auto work = [&] {
        for (int i = 0; i < 10000; ++i)
            count.fetch_add(1, std::memory_order_relaxed);
    };
    std::thread a(work), b(work);
    a.join();
    b.join();
    assert(count.load(std::memory_order_relaxed) == 20000);
}
```

relaxed에서도 fetch_add는 원자적 read-modify-write이다. 이 카운터는 다른 데이터의 게시를 표시하지 않으며 join으로 두 스레드의 종료를 기다리므로 단순 통계에 충분하다.

## 2. 데이터를 생산자에서 소비자로 전달하는 acquire-release

```cpp
#include <atomic>
#include <cassert>
#include <thread>

int main() {
    int payload = 0;
    std::atomic<bool> ready{false};

    std::thread producer([&] {
        payload = 42;
        ready.store(true, std::memory_order_release);
    });
    std::thread consumer([&] {
        while (!ready.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        assert(payload == 42);
    });

    producer.join();
    consumer.join();
}
```

소비자의 acquire load가 생산자의 release store가 기록한 true를 읽으면 두 연산이 synchronizes-with 관계를 이룬다. payload 쓰기가 release store보다 앞서고 payload 읽기가 acquire load보다 뒤에 있으므로 happens-before 관계가 성립한다.

이 예제는 생산자가 한 번만 payload를 쓰며 이후 수정하지 않는 one-shot 전달이다. 반복 게시 및 여러 생산자 구조에는 추가 동기화 프로토콜이 필요하다.

## 3. 둘을 relaxed로 바꿨을 때

ready 자체의 원자성은 유지된다. 그러나 일반 변수 payload의 읽기/쓰기를 연결하는 synchronizes-with 관계가 없어지므로 data race와 정의되지 않은 동작이 발생할 수 있다. 특정 CPU에서 우연히 정상 출력이 나오더라도 이론적으로 안전한 코드가 되지 않는다.

기본 메모리 순서인 seq_cst는 더 강한 순서 보장을 제공한다. 약한 순서로 변경하기 전에는 공유 상태의 계약과 실제 성능 병목을 분석한다.

## 4. 검증과 한계

```sh
g++ -std=c++17 -O1 -g -fsanitize=thread main.cpp -pthread -o main
./main
```

ThreadSanitizer는 동적 실행에서 일부 경쟁 상태를 찾는 데 유용하다. 다만 특정 스케줄이 실행되지 않았거나 알고리즘 자체의 논리 오류인 경우에는 감지되지 않을 수 있다. busy wait를 사용하는 교육용 예제는 실무의 효율적인 대기 메커니즘을 대체하지 않는다. C++20의 atomic wait/notify나 condition_variable을 상황에 맞춰 검토한다.

## 참고 자료

- [C++ 표준 초안: order and consistency](https://eel.is/c++draft/atomics.order)
- [C++ 표준 초안: data races](https://eel.is/c++draft/intro.races)
- [Clang ThreadSanitizer](https://clang.llvm.org/docs/ThreadSanitizer.html)
