---
title: "[C++] std::optional과 std::expected: 값 부재와 오류 정보를 구분하는 설계"
excerpt: "C++17 optional과 C++23 expected의 반환 계약, 정수 파싱 및 예외와의 선택 기준을 실습합니다."
categories:
  - Cpp
tags:
  - C++
  - Optional
  - Expected
  - Error Handling
  - C++23
toc: true
toc_sticky: true
date: 2027-01-01 00:00:00 +0900
last_modified_at: 2027-01-01 00:00:00 +0900
permalink: /cpp/cpp-optional-expected-error-handling/
---

## 실패를 -1로 반환하면 왜 문제가 될까?

정수 파싱 함수에서 변환에 실패하면 -1을 반환하는 코드를 생각하자. 입력 문자열 "-1"은 정상적인 정수이므로 호출자는 실패와 성공을 값만으로 구분할 수 없다. 값의 부재, 구체적인 오류, 정상 결과를 타입으로 표현하는 방식이 유용하다.

## 1. 값의 부재: std::optional

```cpp
#include <array>
#include <optional>
#include <string_view>

std::optional<int> find_index(std::string_view name) {
    const std::array<std::string_view, 3> names{"alpha", "beta", "gamma"};
    for (int i = 0; i < static_cast<int>(names.size()); ++i)
        if (names[i] == name) return i;
    return std::nullopt;
}
```

```cpp
auto pos = find_index("beta");
if (pos) {
    // *pos == 1
}
```

값이 없음이 정상적 경우라면 optional은 명확하다. 발견되지 않은 자세한 이유가 필요하지 않는 사전 조회 등이 예다. 값이 없는 optional을 역참조하면 정해진 조건을 위반하므로 먼저 검사한다. value()는 값 없는 상태에 대해 예외를 던지는 별도 접근 방식이다.

## 2. 오류 이유까지 전달: std::expected

C++23 표준 라이브러리의 expected<T,E>는 값과 오류를 구분한다. 다음은 std::from_chars를 이용한 정수 파싱 예제이다.

```cpp
#include <charconv>
#include <expected>
#include <string_view>
#include <system_error>
#include <cassert>

enum class ParseError { Empty, Invalid, OutOfRange };

std::expected<int, ParseError> parse_int(std::string_view text) {
    if (text.empty()) return std::unexpected(ParseError::Empty);
    int result = 0;
    auto first = text.data();
    auto last = first + text.size();
    const auto r = std::from_chars(first, last, result);
    if (r.ec == std::errc::result_out_of_range)
        return std::unexpected(ParseError::OutOfRange);
    if (r.ec != std::errc{} || r.ptr != last)
        return std::unexpected(ParseError::Invalid);
    return result;
}

int main() {
    assert(parse_int("-1").value() == -1);
    assert(parse_int("0").value() == 0);
    assert(parse_int("12abc").error() == ParseError::Invalid);
    assert(parse_int("").error() == ParseError::Empty);
    assert(parse_int("999999999999999999999999999").error()
           == ParseError::OutOfRange);
}
```

from_chars는 일반적인 정수 파싱에서 선행 공백을 무시하지 않는다. 허용할 입력 형식이 앞뒤 공백이 있는 문자열이라면 별도의 트림 규칙을 정의한다. C++23 및 expected를 지원하는 표준 라이브러리가 필요하다.

## 3. 선택 기준

| 타입 또는 방법 | 적합한 상황 |
| --- | --- |
| optional | 값이 없을 수 있고 이유가 중요하지 않음 |
| expected | 예상 가능한 여러 실패를 호출자가 구분해야 함 |
| 예외 | 호출 경계를 넘는 실패 전달 등 예외 정책에 따른 처리 |
| sentinel | 외부 계약상 고유한 값이 명시된 경우 |

어떤 실패도 무조건 optional로 표현하면 오류 원인이 사라진다. 반대로 단순 조회에 복잡한 오류 enum을 항상 만드는 것도 불필요할 수 있다.

## 4. 테스트

경계값, 음수, 문자 혼합, 공백, 빈 문자열 및 숫자 범위 초과를 포함한다. 호출자 쪽에서 성공과 실패 경로가 각각 적절히 처리되는지 확인한다. 반환 타입이 오류를 표현하더라도 반드시 성공 여부를 검사해야 의미가 있다.

## 참고 자료

- [C++ 표준 초안: optional](https://eel.is/c++draft/optional)
- [C++ 표준 초안: expected](https://eel.is/c++draft/expected)
- [C++ 표준 초안: from_chars](https://eel.is/c++draft/charconv.from.chars)
