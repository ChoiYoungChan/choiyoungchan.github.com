---
title:  "[C++] 가변 매개 변수"
excerpt: Variable parameters in c++

categories:
  - Cpp
tags:
  - [Cpp, C++, Variable parameters, 가변 매개 변수]

toc: true
toc_sticky: true
 
date: 2022-11-21
last_modified_at: 2027-01-02
---

## 가변 매개 변수의 두 방식

C++에서 인자 수를 고정하지 않는 함수는 C 스타일 가변 인자(ellipsis)와 C++11 이후 variadic template로 구현할 수 있습니다. C 스타일 방식은 호출자가 정확한 타입과 개수를 지킨다는 전제가 필요합니다. 가변 인자 목록을 직접 메모리 포인터처럼 해석해서는 안 됩니다. va_list의 구현은 플랫폼과 ABI에 따라 달라집니다.

![개수에 따라 va_arg로 하나씩 읽는 흐름](/assets/images/editorial/cpp-varargs.svg)

## C 스타일 방식

```cpp
#include <cstdarg>
#include <iostream>

void AddWidget(int count, ...) {
    va_list args;
    va_start(args, count);
    for (int i = 0; i < count; ++i)
        std::cout << va_arg(args, int) << ' ';
    va_end(args);
    std::cout << '\n';
}
int main() {
    AddWidget(0);           // 빈 줄
    AddWidget(1, 10);       // 10
    AddWidget(3, 10, 20, 30); // 10 20 30
}
```

va_start는 가변 목록 순회를 시작하며 va_arg는 지정한 타입의 다음 값을 읽습니다. va_end는 순회를 종료합니다. float가 double로, 작은 정수형이 int로 승격되는 규칙을 준수해야 하며, 개수가 실제보다 크거나 읽는 타입이 올바르지 않으면 정의되지 않은 동작이 발생할 수 있습니다. printf처럼 형식 문자열로 타입을 전달하는 함수도 같은 문제를 갖습니다.

## C++17 가변 템플릿으로 타입 안전성 개선

```cpp
#include <iostream>

template<class... Args>
void PrintAll(const Args&... args) {
    ((std::cout << args << ' '), ...);
    std::cout << '\n';
}

int main() {
    PrintAll(10, "stage", 2.5);
    PrintAll();
}
```

컴파일러가 각 인자의 타입을 알고 스트림 삽입 가능 여부를 검사합니다. 첫 호출은 10 stage 2.5를 출력합니다. 템플릿은 인자 조합에 따라 인스턴스가 생성되므로 코드 크기도 고려합니다.

## 실무 적용 기준

기존 C API나 ABI를 유지해야 하면 C 스타일 방식을 사용하되 타입과 개수를 계약으로 강제합니다. C++ 내부 함수, 로깅, 여러 타입의 인수 전달에는 가변 템플릿을 우선 검토합니다. 같은 타입의 가변 개수라면 vector나 initializer_list가 더 명확할 때도 있습니다. 정상 입력뿐 아니라 빈 인자, 최대 개수, 타입 불일치를 별도 검토합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
