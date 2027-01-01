---
title: "[C++] C++20 Concepts와 requires: 템플릿의 타입 계약을 명확히 표현하기"
excerpt: "Concepts를 사용해 컴파일 타임 조건을 표현하고 함수 오버로드 선택, requires expression과 static_assert를 실습합니다."
categories:
  - Cpp
tags:
  - C++
  - Concepts
  - Templates
  - Requires
  - C++20
toc: true
toc_sticky: true
date: 2027-01-01 00:31:06 +0900
last_modified_at: 2027-01-02
permalink: /cpp/cpp20-concepts-requires-contract/
---

## 템플릿 함수의 오류가 구현 깊숙한 곳에서 발생하면

C++ 템플릿은 여러 자료형을 이용한 코드 재사용을 가능하게 한다. 그러나 함수가 요구하는 연산을 지원하지 않는 자료형이 전달되면 복잡한 인스턴스화 오류가 발생하기 쉽다. C++20 Concepts는 타입에 필요한 조건을 선언적으로 표현하는 언어 기능이다.

## 1. 표준 Concept 사용

```cpp
#include <concepts>
#include <cassert>

template <std::integral T>
constexpr T twice(T value) {
    return value + value;
}

static_assert(twice(5) == 10);

int main() {
    assert(twice(3L) == 6L);
    // twice(1.5); // integral 조건을 충족하지 않음
}
```

std::integral<T>는 정수 타입을 대상으로 한다. bool도 integral 조건을 만족한다는 점에 유의한다. 숫자 연산에서 bool을 제외하고 싶다면 추가 제약을 표현할 수 있다. 또한 정수 타입이라고 덧셈 오버플로가 사라지는 것은 아니다.

## 2. 직접 Concept 작성

```cpp
#include <concepts>
#include <string>
#include <cstddef>

template <class T>
concept HasSize = requires(const T& item) {
    { item.size() } -> std::convertible_to<std::size_t>;
};

template <HasSize T>
std::size_t count_elements(const T& item) {
    return static_cast<std::size_t>(item.size());
}

static_assert(HasSize<std::string>);
static_assert(!HasSize<int>);
```

requires expression은 실제 객체의 메서드를 실행하지 않는다. 요구하는 표현식이 문법적으로 유효한지 확인하고 반환값 제약도 검사한다. std::convertible_to는 해당 변환 요구를 표현하며 size 값의 실제 의미나 오버플로 가능성까지 자동 검증하지는 않는다.

## 3. 조건을 만족하는 오버로드 선택

```cpp
template <typename T>
const char* describe(const T&) {
    return "generic";
}

template <HasSize T>
const char* describe(const T&) {
    return "sized";
}
```

HasSize를 만족하는 타입에는 더 제약된 오버로드가 선택될 수 있다. 여러 사용자 정의 Concept을 조합할 때에는 컴파일러가 제약의 관계를 어떻게 판단하는지도 중요하다. 우연히 논리적으로 같은 조건을 다른 표현으로 쓰는 경우 제약 subsumption 규칙에 따라 오버로드가 모호할 수 있으므로 공통 Concept의 재사용을 고려한다.

## 4. 무엇을 검증해야 하는가?

- 정상 타입 및 의도적으로 제외할 타입에 static_assert 적용.
- 표현식은 유효하지만 잘못된 의미를 갖는 타입의 동작 테스트.
- const, reference, move-only 등 실제 호출자의 타입 조건 확인.
- C++20을 지원하는 컴파일러 및 표준 라이브러리에서 빌드.

Concept은 정적 인터페이스 계약을 명확히 표현하지만 동작의 정확성을 증명하지는 않는다. 정렬 비교자가 strict weak ordering을 실제로 만족하는지처럼 의미적 요구사항은 별도 테스트와 설계가 필요하다.

## 5. 복합 요구사항과 정상·실패 타입 테스트

![제약 조건 검사에서 오버로드 선택으로 이어지는 과정](/assets/images/editorial/cpp-concepts-contract.svg)

HasSize처럼 표현식의 유효성을 보는 Concept을 조합해 읽기 전용 크기 조회 인터페이스를 표현할 수 있습니다. 배열과 다른 범위를 함께 지원하려면 std::ranges::sized_range 같은 표준 계약을 검토합니다.

~~~cpp
#include <concepts>
#include <type_traits>
#include <cassert>
#include <string>

template<class T>
concept Number = std::integral<T> && !std::same_as<std::remove_cv_t<T>,bool>;

template<Number T>
constexpr T zero() { return T{0}; }

template<class T>
concept HasEmpty = requires(const T& x) {
    { x.empty() } -> std::convertible_to<bool>;
};

template<class T>
const char* kind(const T&) { return "other"; }

template<HasEmpty T>
const char* kind(const T&) { return "container"; }

int main() {
    static_assert(Number<int>);
    static_assert(!Number<bool>);
    static_assert(!Number<const bool>);
    static_assert(zero<long>() == 0);
    static_assert(HasEmpty<std::string>);
    static_assert(!HasEmpty<int>);
    assert(std::string(kind(std::string("a"))) == "container");
    assert(std::string(kind(42)) == "other");
}
~~~

기존의 제약 대상만 검사하는 requires 표현식은 오버로드 선택에서 유용합니다. C++20 빌드 옵션으로 컴파일합니다. 제약을 만족하는데도 함수 본문에서 추가 연산을 요구하면 오류는 다시 본문에서 발생하므로 실제 구현에서 필요로 하는 연산과 Concept을 함께 검토합니다.

주의: Number는 std::remove_cv_t<T>로 const/volatile을 제거하여 bool 계열을 제외합니다. 참조 타입까지 정규화할 필요가 있는 인터페이스에서는 std::remove_cvref_t<T>를 고려합니다.

## 참고 자료

- [C++ 표준 초안: Template constraints](https://eel.is/c++draft/temp.constr)
- [C++ 표준 초안: Requires expressions](https://eel.is/c++draft/expr.prim.req)

[Top](#){: .btn .btn--primary }{: .align-right}
