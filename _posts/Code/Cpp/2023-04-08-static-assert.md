---
title:  "[C++] static_assert란?"
excerpt: static_assert in C++

categories:
  - Cpp
tags:
  - [Programming, c++, static_assert, Cpp]

toc: true
toc_sticky: true
 
date: 2023-04-08
last_modified_at: 2027-01-01
---

## static_assert란?

C++11에서 도입된 static_assert는 컴파일 시 값이 성립하는지 검증하는 선언입니다. 런타임 assert와 달리 실행 파일이 생성되기 전에 조건 위반을 발견할 수 있습니다. C++17부터는 진단 메시지를 생략할 수 있습니다. static_assert는 매크로가 아니며, true인 상수 표현식은 정상적으로 컴파일됩니다.

![컴파일 타임 조건 검사: true면 빌드, false면 진단](/assets/images/editorial/cpp-static-assert.svg)

## 타입 조건을 검증하는 컴파일 가능한 예제

```cpp
#include <iostream>
#include <type_traits>

template<class T>
void print_integer(T value) {
    static_assert(std::is_integral_v<T>,
                  "T must be an integral type");
    std::cout << value << '\n';
}

int main() {
    static_assert(sizeof(char) == 1);
    print_integer(10);
    // print_integer("text"); // 주석 해제 시 컴파일 오류
}
```

`g++ -std=c++17 example.cpp -o example`로 컴파일하면 10을 출력합니다. 문자열을 전달하는 줄을 활성화하면 타입 조건을 위반하여 컴파일이 실패합니다. `static_assert(1 == 0, "false condition");`은 항상 거짓이므로 역시 오류를 발생시킵니다.

## 실무 예시: 자료구조의 계약 강제

```cpp
#include <cstddef>

template<std::size_t N>
struct RingBuffer {
    static_assert(N > 0, "Capacity must be positive");
    static_assert((N & (N - 1)) == 0,
                  "Capacity must be a power of two");
    int data[N];
};

int main() {
    RingBuffer<8> buffer{};
    buffer.data[0] = 42;
    return buffer.data[0] == 42 ? 0 : 1;
}
```

크기가 2의 거듭제곱이면 모듈러 인덱스 계산에 비트 마스크를 사용하는 설계를 고려할 수 있습니다. 이 자료구조는 용량만 검사하며 동시성이나 삽입·삭제 구현까지 자동으로 검증하지 않습니다.

비교: static_assert는 컴파일 시간 계약, assert는 디버그 실행 중 가정 확인(NDEBUG에서 비활성화 가능), 예외 및 반환값은 사용자의 동적 입력과 복구할 수 있는 오류 처리에 사용합니다. 파일 내용이나 네트워크 응답처럼 실제 실행 때 결정되는 조건을 static_assert로 검사할 수는 없습니다.

[Top](#){: .btn .btn--primary }{: .align-right}
