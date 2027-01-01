---
title: "[C++] std::scoped_lock으로 두 mutex의 교착 상태 방지하기"
excerpt: "여러 객체를 동시에 수정할 때 잠금 순서와 std::scoped_lock을 이용하여 교착 상태를 예방하는 예제입니다."
categories:
  - "Cpp"
tags:
  - "C++"
  - "동시성"
  - "mutex"
  - "데드락"
toc: true
toc_sticky: true
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-02
permalink: /cpp/cpp-scoped-lock-deadlock-prevention/
---

## 두 계좌를 동시에 수정할 때 발생하는 문제

계좌 A에서 B로 100을 이체하는 스레드가 A의 mutex를 잡고 B를 기다리는 동시에, B에서 A로 이체하는 스레드가 B를 잡고 A를 기다리면 두 스레드는 영원히 진행하지 못한다. 이를 교착 상태(deadlock)라고 한다.

잠금 하나를 RAII로 관리하는 것과 여러 잠금의 획득을 조정하는 것은 별개의 문제다.

## 1. C++17의 scoped_lock

`std::scoped_lock`에 mutex 여러 개를 전달하면 교착 상태를 회피하는 잠금 알고리즘을 사용한다. 범위를 벗어날 때 획득한 잠금을 해제하므로 예외나 조기 반환에도 대응한다.

```cpp
#include <mutex>
#include <thread>
#include <cassert>

struct Account {
    std::mutex m;
    int balance;
    explicit Account(int n) : balance(n) {}
};

bool transfer(Account& from, Account& to, int amount) {
    if (&from == &to || amount <= 0) return false;
    std::scoped_lock lock(from.m, to.m);
    if (from.balance < amount) return false;
    from.balance -= amount;
    to.balance += amount;
    return true;
}

int main() {
    Account a(1000), b(1000);
    bool ok1 = false, ok2 = false;
    std::thread t1([&] { ok1 = transfer(a,b,100); });
    std::thread t2([&] { ok2 = transfer(b,a,50); });
    t1.join();
    t2.join();
    assert(ok1 && ok2);
    assert(a.balance == 950 && b.balance == 1050);
}
```

컴파일: `g++ -std=c++17 -pthread main.cpp -o transfer`. 기대 결과는 assert 실패 없이 종료하는 것이다. 검증용 assert는 NDEBUG를 정의하지 않은 빌드에서 활성화된다. 이체 자체는 assert 밖에서 수행하므로 릴리스 빌드에서도 생략되지 않는다.

## 2. 잠금 범위 설계

- 동일한 mutex를 두 번 넘기지 않는다. 예제의 자기 자신 이체 검사가 이를 막는다.
- 잠금 안에서 네트워크 요청이나 사용자 콜백을 수행하지 않는다. 호출자가 어떤 잠금을 잡는지 알 수 없기 때문이다.
- 다른 코드도 동일한 공유 데이터에 접근할 때 잠금 규약을 준수해야 한다. scoped_lock만 추가했다고 데이터 경합 전체가 사라지지는 않는다.

잠금이 하나뿐이라면 lock_guard도 적절하다. 조건 변수처럼 잠금을 중간에 풀거나 재획득해야 한다면 unique_lock을 고려한다. 여러 잠금에 대해 scoped_lock이 편리해도 모든 외부 자원의 순환 대기까지 자동으로 제거하지는 않는다.

## 참고

- [C++ Core Guidelines: concurrency](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-concurrency)
- [RAII로 자원 해제 관리](/cpp/cpp-raii-resource-cleanup/)

## 순환 대기와 잠금 규약

![두 스레드의 순환 대기와 복수 잠금 획득](/assets/images/editorial/cpp-scoped-lock.svg)

A→B와 B→A가 동시에 대기하는 구조에서 서로의 잠금을 보유한 채 기다리면 순환 대기가 생깁니다. 대안은 전역 잠금 정렬 규약 또는 scoped_lock처럼 한 호출에 복수 mutex를 넘기는 방식입니다. 두 방법을 섞을 때도 다른 잠금과의 관계를 검토해야 합니다.

### 다중 작업에서의 불변 조건 테스트

기존 예제의 이체 함수에 대해 다음 테스트를 추가합니다.

~~~cpp
void stress() {
    Account a(10000), b(10000);
    std::thread t1([&]{
        for (int i=0; i<1000; ++i) transfer(a,b,1);
    });
    std::thread t2([&]{
        for (int i=0; i<1000; ++i) transfer(b,a,1);
    });
    t1.join(); t2.join();
    assert(a.balance == 10000);
    assert(b.balance == 10000);
    assert(!transfer(a,a,1));
    assert(!transfer(a,b,0));
}
~~~

반복 실행 시 두 계좌 합계가 항상 유지되는지 확인합니다. 작업 스레드가 끝나기 전 잔액을 읽는다면 독자도 동일한 잠금 규약이 필요합니다. 예제 int 타입은 설명용입니다. 실제 금융 시스템은 정수 최소 단위, 오버플로 체크, DB 트랜잭션, 영속성, 재시도 시 중복 반영 방지까지 고려해야 합니다.

단일 스트레스 테스트 성공만으로 교착이 불가능하다고 증명하지는 못합니다. 순환 대기를 만드는 잠금 관계, 시간 초과, ThreadSanitizer가 지원되는 환경의 데이터 경합 탐지를 함께 사용하세요.

[Top](#){: .btn .btn--primary }{: .align-right}
