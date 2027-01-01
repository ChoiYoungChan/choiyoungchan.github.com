---
title:  "[C++] C++에서 3항연산자(ternary operator) 기본 개념 및 사용법 정리(C++ 코드 포함)"
excerpt: ternary operator

categories:
  - Cpp
tags:
  - [Programming, c++, ternary operator, Cpp]

toc: true
toc_sticky: true
 
date: 2022-08-12
last_modified_at: 2027-01-01
---

## 삼항 연산자의 개념

C++에서 `condition ? value_if_true : value_if_false`는 조건에 따라 두 식 중 하나를 선택하는 조건 연산자입니다. 일반적인 if문과 달리 결과가 하나의 표현식이므로, 변수 초기화나 반환값 결정에 사용할 수 있습니다. 조건이 true라면 콜론 앞의 식만 평가하고 false라면 뒤의 식만 평가합니다.

![조건 연산자가 참 또는 거짓에 해당하는 표현식만 선택하는 과정](/assets/images/editorial/cpp-terary-operator.svg)

## 실행 가능한 기본 예제

```cpp
#include <iostream>
#include <string_view>

int main() {
    int a = 10, b = 15;
    int bigger = (a > b) ? a : b;
    std::string_view label = (a < b) ? "a < b" : "a >= b";
    std::cout << bigger << '\n' << label << '\n';

    const int price = 12000;
    const bool member = true;
    const int charged = member ? price * 9 / 10 : price;
    std::cout << charged << '\n';
}
```

실행 결과는 15, a < b, 10800입니다. a가 b보다 작은 경우에는 b가 더 큰 값이라는 점에 주의합니다. 할인 계산 예제는 정수 단위의 단순 계산이며 실제 결제에서는 반올림, 화폐 단위, 세금 규칙을 별도로 설계합니다.

## if문과 비교

```cpp
int maxValue;
if (a > b) {
    maxValue = a;
} else {
    maxValue = b;
}
```

이 코드는 `int maxValue = a > b ? a : b;`와 같은 의도를 표현합니다. 단, 실제 로직에서 여러 변수를 동시에 변경하거나 로그를 기록하는 조건이면 if문이 흐름을 더 명확하게 보여 줍니다.

## 주의할 점: 타입과 평가

두 결과식의 타입이 서로 다르면 C++의 조건 표현식 규칙에 따라 변환되거나 컴파일 오류가 날 수 있습니다. 예를 들어 `auto x = true ? 1 : 2.5;`는 결과 타입이 double입니다. 복잡한 중첩 삼항 연산자 또는 콤마 연산자를 섞으면 실행 순서를 이해하기 어려우므로 여러 조건이라면 일반 if/else를 추천합니다.

실무에서는 UI의 간단한 상태 표시, 단일 기본값 선택, 작은 수치 계산 등 결과 하나를 선택할 때 사용하면 좋습니다. 반환값이 같고 가독성이 명확하다면 표준 라이브러리의 `std::max`와 같은 함수도 대안입니다.

[Top](#){: .btn .btn--primary }{: .align-right}
