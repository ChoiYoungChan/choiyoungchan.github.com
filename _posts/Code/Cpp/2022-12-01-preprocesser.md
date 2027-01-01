---
title:  "[C++] 전처리기 preprocesser"
excerpt: preprocesser in c++

categories:
  - Cpp
tags:
  - [Cpp, C++, preprocesser, 전처리기]

toc: true
toc_sticky: true
 
date: 2022-12-01
last_modified_at: 2027-01-01
---

## 전처리기(Preprocessor)란?

전처리란 컴파일러가 소스 파일을 번역하기 전 수행하는 단계입니다. `#include`는 헤더를 포함하고 `#define`은 매크로를 정의하며 `#if`, `#ifdef` 등은 조건에 따라 코드를 포함하거나 제외합니다. 별도의 프로그램으로 제공될 수도 있지만 현대 컴파일러에선 내부 기능으로 통합되는 경우도 있습니다. `#region`은 표준 C++ 전처리 지시자가 아닙니다.

![헤더 포함과 조건부 컴파일 이후 번역·링크가 이루어지는 빌드 흐름](/assets/images/editorial/cpp-preprocesser.svg)

## 헤더 포함과 중복 선언 방지

`#include <iostream>`은 일반적으로 시스템 헤더 검색 경로에서 찾으며, `#include "config.h"`는 구현 및 검색 옵션에 따라 소스 파일의 디렉터리 등을 우선 조회합니다. 중복 포함을 방지할 때는 다음과 같은 include guard를 사용할 수 있습니다.

```cpp
#ifndef MY_PROJECT_CONFIG_H
#define MY_PROJECT_CONFIG_H
constexpr int maxConnections = 64;
#endif
```

`#pragma once`도 널리 지원되지만 표준이 보장하는 include guard와 달리 컴파일러별 지원을 확인해야 합니다.

## C++17 실행 예제: 개발용 로그 옵션

```cpp
#include <iostream>

int main() {
#ifdef ENABLE_DEBUG_LOG
    std::cout << "debug logging enabled\n";
#else
    std::cout << "release mode\n";
#endif
    std::cout << "application running\n";
}
```

GCC/Clang 환경에서 `g++ -std=c++17 example.cpp -o app`으로 빌드하면 release mode가 표시됩니다. `g++ -std=c++17 -DENABLE_DEBUG_LOG example.cpp -o app`으로 컴파일하면 debug logging enabled가 표시됩니다. 두 경우 마지막 줄은 application running입니다.

## 전처리 결과 확인과 실무 적용

`g++ -E example.cpp`를 실행하면 전처리된 번역 단위를 볼 수 있습니다. 표준 헤더가 길게 포함되므로 실제 관심 있는 함수 주변을 찾아보면 좋습니다. `g++ -c example.cpp`는 목적 파일까지 만들고 링크는 생략하는 명령입니다.

OS마다 API가 달라 구현을 선택해야 할 때 조건부 컴파일이 유용합니다. 반면 실행 중 설정을 통해 기능을 켜고 끄는 기능은 런타임 조건문이 더 적합합니다. 전처리기는 C++ 타입을 확인하지 않으므로 수치 상수와 계산은 가능하면 constexpr 및 타입이 명확한 함수를 이용합니다.

관련 글: [C++ 매크로](/cpp/define/).

[Top](#){: .btn .btn--primary }{: .align-right}
