---
title: "[C++] 이동 의미론과 noexcept: std::move가 실제 이동을 보장하지 않는 이유"
excerpt: "lvalue/rvalue, 이동 생성자, noexcept와 move_if_noexcept의 역할을 간단한 C++17 실험으로 확인합니다."
categories:
  - Cpp
tags:
  - C++
  - Move Semantics
  - noexcept
  - STL
  - Performance
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /cpp/cpp-move-noexcept-vector/
---

## std::move는 메모리를 이동하는 함수일까?

std::move(x)는 x를 이동 생성자나 이동 대입 연산자가 받을 수 있도록 rvalue로 취급하게 하는 캐스트다. 직접 데이터 복사나 메모리 이전을 실행하지 않는다. 실제로 어떻게 처리되는지는 타입에 제공된 생성자 및 연산자에 달려 있다.

```cpp
#include <string>
#include <utility>

std::string a = "hello";
std::string b = std::move(a);
// b는 "hello"를 소유하며, a는 유효하지만 값은 명시되지 않음.
a = "reused";
```

이동 후 원본 객체는 타입의 계약에 따라 유효하지만 값이 명시되지 않을 수 있다. 표준 라이브러리 타입의 이동 후 객체가 항상 비어 있다고 가정하지 않는다.

## 1. vector 재할당에서 noexcept의 의미

vector의 저장소가 변경되면 요소를 새 저장소로 옮겨야 한다. 이동 생성자가 예외를 던질 수 있고 복사가 가능하다면, 강한 예외 보장을 유지하기 위해 구현은 복사를 선택할 수 있다.

```cpp
#include <iostream>
#include <utility>
#include <vector>

struct Item {
    std::vector<int> data;
    explicit Item(int n) : data(n) {}

    Item(const Item& other) : data(other.data) {
        std::cout << "copy\n";
    }
    Item(Item&& other) noexcept : data(std::move(other.data)) {
        std::cout << "move\n";
    }
};

int main() {
    std::vector<Item> items;
    items.emplace_back(1000);
    items.reserve(items.capacity() + 1);
}
```

이 예제에서 reserve는 기존 용량보다 큰 값을 요청하므로 재할당된다. 복사와 이동 중 무엇이 선택되는지 출력을 관찰한다. noexcept를 제거한 뒤 다시 실행하면 일반적인 표준 라이브러리 구현의 선택이 달라질 수 있다. 모든 구현의 내부 알고리즘과 출력이 반드시 같다는 의미는 아니다.

## 2. move_if_noexcept 계약

```cpp
#include <type_traits>
#include <utility>

static_assert(std::is_nothrow_move_constructible_v<Item>);
static_assert(std::is_same_v<
    decltype(std::move_if_noexcept(std::declval<Item&>())), Item&&>);
```

move_if_noexcept는 타입의 이동 생성이 예외를 던지지 않거나 복사가 불가능할 경우 rvalue 참조를 반환한다. 그렇지 않을 때에는 const lvalue 참조를 반환하여 복사 경로를 선택할 수 있게 한다.

단지 성능을 높이려고 실제로 예외가 발생하는 함수를 noexcept로 선언하면, 해당 예외가 함수 밖으로 전파될 때 std::terminate가 호출된다. 선언은 실제 구현의 보장과 일치해야 한다.

## 3. const와 이동의 함정

```cpp
const std::string source = "payload";
std::string result = std::move(source);
```

위 코드에서 source는 const이므로 std::move 결과는 const std::string&&이다. 일반적인 string 이동 생성자는 원본을 수정해야 하므로 const rvalue를 받는 이동 생성자가 아닌 복사 생성자가 선택된다.

또한 지역값을 반환할 때 무조건 return std::move(local);을 사용하면 이름 있는 반환값 최적화(NRVO)를 방해할 수 있다. 기본 반환 방식과 컴파일러의 복사 생략 규칙을 먼저 고려한다.

## 4. 검증 기준

복사·이동 생성자 호출 횟수뿐 아니라 메모리 할당 수와 실행 시간을 측정한다. 최적화 옵션, 라이브러리와 데이터 크기를 동일하게 고정한다. 클래스는 가능하면 기본 타입의 소유권 규칙을 활용해 Rule of Zero를 지키고, 별도 자원 관리가 반드시 필요할 때만 복사·이동·소멸 계약을 직접 정의한다.



![vector 이동 — 기존 요소 — noexcept → 이동 후보 — 예외 가능 → 복사 후보](/assets/images/editorial/cpp-move-noexcept-vector-deep-dive.svg)

*vector 이동 개념도 (설명용).*

## 5. 예외 보장에 따라 다른 재할당 경로를 재현한다

다음 템플릿은 이동 생성자의 noexcept 조건을 바꾸면서 타입 특성과 실제 라이브러리의 재할당 결과를 비교한다.

~~~cpp
#include <vector>
#include <utility>
#include <type_traits>
#include <cassert>
#include <iostream>

template<bool NoThrow>
struct Value {
    inline static int copies=0, moves=0;
    int data=0;
    explicit Value(int d):data(d){}
    Value(const Value& x):data(x.data){ ++copies; }
    Value(Value&& x) noexcept(NoThrow):data(x.data){ ++moves; }
};
int main(){
    static_assert(std::is_same_v<
        decltype(std::move_if_noexcept(std::declval<Value<true>&>())),
        Value<true>&&>);
    static_assert(std::is_same_v<
        decltype(std::move_if_noexcept(std::declval<Value<false>&>())),
        const Value<false>&>);
    std::vector<Value<true>> a;
    std::vector<Value<false>> b;
    a.emplace_back(7); b.emplace_back(9);
    a.reserve(a.capacity()+1);
    b.reserve(b.capacity()+1);
    assert(a[0].data==7 && b[0].data==9);
    std::cout << Value<true>::copies << ',' << Value<true>::moves
              << '\n' << Value<false>::copies << ','
              << Value<false>::moves << '\n';
}
~~~

이 예제를 g++ C++17 환경에서 실행했을 때 첫 타입은 0,1 (이동), 두 번째는 1,0 (복사)가 관찰되었다. 테스트에서 표준이 명시하는 타입 반환 및 데이터 보존을 assertion으로 검증하고 구현상 실제 이동/복사 횟수는 측정값으로 취급한다. 복사 불가능하며 이동이 실패할 수 있는 타입은 재할당 시 강한 예외 보장에 예외가 발생할 수 있다.

## 6. 설계 시 주의점

자원 관리 클래스는 기존 vector, unique_ptr, string 등의 이동 계약을 활용하도록 기본 생성자를 선호한다. 이동 후 소유권의 중복 해제나 내부 포인터의 수명 문제를 따로 검사한다. noexcept가 실제로 참인지 확인하지 않고 붙이면 라이브러리 최적화뿐 아니라 오류 전파 방식까지 바뀔 수 있다.

## 참고 자료

- [C++ 표준 초안: move, forward, move_if_noexcept](https://eel.is/c++draft/forward)
- [C++ 표준 초안: vector capacity](https://eel.is/c++draft/vector.capacity)
