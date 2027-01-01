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
last_modified_at: 2027-01-02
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

## 5. 메모리 순서와 대기 방식은 별개입니다

![생산자의 payload 쓰기와 release store, 소비자 acquire load의 happens-before](/assets/images/editorial/cpp-acquire-release-order.svg)

C++20에서는 busy wait 대신 atomic의 wait/notify를 사용할 수 있습니다. 다음 예시는 한 번의 메시지 게시를 수행하며 일반 payload를 먼저 쓰고 ready에 release로 게시합니다.

~~~cpp
#include <atomic>
#include <cassert>
#include <thread>

int main() {
    int payload=0;
    std::atomic<bool> ready{false};
    std::thread consumer([&] {
        ready.wait(false,std::memory_order_acquire);
        assert(payload==42);
    });
    std::thread producer([&] {
        payload=42;
        ready.store(true,std::memory_order_release);
        ready.notify_one();
    });
    producer.join();
    consumer.join();
}
~~~

C++20을 지원하는 컴파일러에서 -pthread 옵션으로 빌드합니다. wait(false)는 ready의 값이 false와 달라질 때까지 대기하는 동작입니다. release store와 acquire load(여기서는 wait의 읽기)가 연결을 이루며 notify_one 자체가 일반 데이터의 메모리 순서를 대신 보장하는 것은 아닙니다.

게시 상태가 다시 false로 돌아가는 반복 프로토콜에는 상태 변화를 놓치는 ABA 문제를 포함할 수 있으므로 카운터, 큐 또는 condition_variable 같은 구조로 별도 계약을 설계합니다.

## 선택 기준

독립 카운터는 relaxed, 쓰기 완료된 데이터를 다른 스레드에 게시하는 flag는 release/acquire, 여러 원자 객체의 일관된 순서가 필요하거나 확신이 없다면 seq_cst를 먼저 고려합니다. 다수 데이터의 일관된 수정이 필요한 구조에는 mutex가 더 이해하기 쉬울 수 있습니다. 복수 실행의 성공만으로 데이터 경합이 없음을 증명하지는 못하며, 정확성 규칙과 성능을 각각 검증해야 합니다.

## 참고 자료

- [C++ 표준 초안: order and consistency](https://eel.is/c++draft/atomics.order)
- [C++ 표준 초안: data races](https://eel.is/c++draft/intro.races)
- [Clang ThreadSanitizer](https://clang.llvm.org/docs/ThreadSanitizer.html)

[Top](#){: .btn .btn--primary }{: .align-right}
