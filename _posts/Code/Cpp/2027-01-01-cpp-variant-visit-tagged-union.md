---
title: "[C++] std::variant와 std::visit: 여러 데이터 타입을 안전하게 처리하기"
excerpt: "C++17 tagged union의 타입 선택과 visitor, 완전한 오버로드 처리와 valueless 상태를 예제로 설명합니다."
categories:
  - Cpp
tags:
  - C++
  - Variant
  - Visitor
  - Type Safety
  - C++17
toc: true
toc_sticky: true
date: 2027-01-01 01:37:17 +0900
last_modified_at: 2027-01-02
permalink: /cpp/cpp-variant-visit-tagged-union/
---

## 하나의 값이 여러 데이터 타입 중 하나일 때

설정 값이 정수, 문자열 또는 불리언 중 하나가 될 수 있다면 기반 클래스와 파생 클래스를 만들 수도 있다. 대안 타입의 종류가 컴파일 시점에 고정되어 있다면 std::variant를 고려할 수 있다. variant는 여러 대안 중 현재 값의 타입을 관리하는 type-safe union이다.

## 1. 값 조회와 방문자

```cpp
#include <variant>
#include <string>
#include <iostream>
#include <cassert>

using Setting = std::variant<int, std::string, bool>;

template <class... Ts>
struct Overloaded : Ts... {
    using Ts::operator()...;
};
template <class... Ts>
Overloaded(Ts...) -> Overloaded<Ts...>;

int main() {
    Setting value = std::string("dark");
    assert(std::holds_alternative<std::string>(value));

    std::visit(Overloaded{
        [](int n) { std::cout << "number:" << n << '\n'; },
        [](const std::string& s) { std::cout << "text:" << s << '\n'; },
        [](bool b) { std::cout << "flag:" << b << '\n'; }
    }, value);

    if (const auto* ptr = std::get_if<std::string>(&value))
        assert(*ptr == "dark");
}
```

std::get<T>는 현재 대안이 T가 아닐 때 bad_variant_access를 던진다. std::get_if<T>는 해당 타입이 아니면 nullptr를 반환한다. 각 타입별 동작을 완전하게 표현하는 경우 std::visit을 사용하면 편리하다.

방문자의 반환 타입은 허용되는 모든 대안 조합에서 호환되어야 한다. 위 예제의 방문자는 모두 void를 반환한다.

## 2. 타입 정의가 늘어났을 때

새 타입 double을 Setting에 추가했다면 visitor에서도 처리 방식을 정의한다. double을 빠뜨려도 다른 오버로드 변환과 일치할 여지가 있는 경우가 있으므로 무조건 컴파일 오류가 발생한다고 가정할 수는 없다. 필요한 경우 정확한 타입을 검사하는 visitor를 만들거나 일반 catch-all 오버로드에 컴파일 시간 오류를 구성한다.

variant는 대안 중 가장 큰 객체를 담을 수 있는 공간과 타입 정보를 유지한다. 문자열의 동적 메모리는 별도로 할당될 수 있다. 기반 클래스 포인터 대신 variant를 사용한다고 항상 메모리나 성능에서 이득이 생기는 것은 아니다.

## 3. 예외 발생 시 상태

일부 타입 변경·생성 과정에서 예외가 발생하면 variant가 valueless_by_exception 상태가 될 수 있다. 모든 값에 대한 상태 계약을 고려하고 예외를 던질 가능성이 있는 타입의 이동과 교체 동작을 확인한다.

대안이 비어 있는 상태도 정상적으로 표현해야 한다면 std::monostate를 대안으로 포함하거나 별도의 optional을 사용한다. 단순히 기본 생성된 variant가 항상 "값 없음"을 뜻하지는 않는다. 일반적으로 기본 생성은 첫 번째 대안을 값 초기화한다.

## 4. 다른 방식과 비교

- variant: 가능한 타입 집합이 컴파일 시점에 정해져 있음.
- 상속 및 가상 메서드: 개방형 파생 타입과 공통 행동 인터페이스.
- std::any: 더 일반적인 타입 저장, 호출자가 실제 타입을 알고 확인해야 함.

테스트에서는 각 대안의 생성, 변경, 잘못된 get 호출과 visitor 결과를 검사한다. 타입 집합을 바꿀 때 직렬화 형식의 호환성도 확인한다.

## 5. 모든 대안을 명시적으로 검사하는 visitor

![variant의 활성 타입 태그와 visitor 분기](/assets/images/editorial/cpp-variant-exhaustive.svg)

일반적인 generic lambda를 사용하면 새 타입이 추가되었을 때 의도치 않은 암묵 변환을 허용할 수 있습니다. 아래 C++17 예시는 constexpr if와 타입 특성을 사용해 정확한 타입마다 처리를 정의합니다.

~~~cpp
#include <cassert>
#include <string>
#include <type_traits>
#include <variant>
template<class> inline constexpr bool always_false=false;

using Event=std::variant<std::monostate,int,std::string>;
std::string describe(const Event& e) {
    return std::visit([](const auto& x)->std::string {
        using T=std::decay_t<decltype(x)>;
        if constexpr (std::is_same_v<T,std::monostate>) return "empty";
        else if constexpr (std::is_same_v<T,int>) return std::to_string(x);
        else if constexpr (std::is_same_v<T,std::string>) return x;
        else static_assert(always_false<T>,"unhandled Event alternative");
    },e);
}
int main() {
    Event e;
    assert(describe(e)=="empty");
    e=42;
    assert(describe(e)=="42");
    e=std::string("hello");
    assert(describe(e)=="hello");
    assert(std::get_if<int>(&e)==nullptr);
    try { (void)std::get<int>(e); assert(false); }
    catch(const std::bad_variant_access&) {}
}
~~~

새 대안을 추가하고 visitor에 아직 처리 방식이 없다면 마지막 static_assert로 컴파일 실패를 유도합니다. std::monostate가 첫 타입인 경우 기본 생성 Event는 빈 상태를 표현합니다. 반면 valueless_by_exception은 타입의 생성/변경 과정에 예외가 발생하는 별도 상황입니다. 두 경우를 같은 값으로 취급해서는 안 됩니다.

직렬화 시 variant.index()를 영구 식별자로 저장하면 타입 순서를 바꿨을 때 기존 레코드를 잘못 해석할 수 있으므로 안정적인 명시적 태그와 버전 필드를 사용하세요.

## 참고 자료

- [C++ 표준 초안: variant](https://eel.is/c++draft/variant)
- [C++ 표준 초안: variant visitation](https://eel.is/c++draft/variant.visit)

[Top](#){: .btn .btn--primary }{: .align-right}
