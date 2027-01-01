---
title:  "[C++] Interface란"
excerpt: C++ 에서 사용하는 Interface란

categories:
  - Cpp
tags:
  - [Cpp, C++, Interface, 인터페이스]

toc: true
toc_sticky: true
 
date: 2022-12-08
last_modified_at: 2027-01-01
---

## C++ 인터페이스의 개념

C#과 Java에는 interface 키워드가 있지만 표준 C++에는 별도의 인터페이스 문법이 없습니다. 일반적으로 순수 가상 함수(pure virtual function)를 가진 추상 클래스로 계약을 정의합니다. Visual C++의 `__interface`는 Microsoft 확장이므로 모든 컴파일러에서 실행되는 표준 C++ 예제로 사용하면 안 됩니다.

![서비스가 추상 인터페이스를 통해 구현체를 호출하는 구조](/assets/images/editorial/cpp-interface.svg)

순수 가상 함수의 선언은 `virtual void write() = 0;`과 같습니다. 해당 클래스를 직접 생성할 수 없으며, 파생 클래스가 필요한 함수를 구현하면 인스턴스를 만들 수 있습니다. 기반 클래스의 포인터로 파생 객체를 삭제할 수 있다면 기반 클래스 소멸자는 virtual로 선언해야 합니다.

## 표준 C++17 예제: 보고서 출력 방식 교체

```cpp
#include <iostream>
#include <string_view>

struct IWriter {
    virtual ~IWriter() = default;
    virtual void write(std::string_view text) = 0;
};

class ConsoleWriter final : public IWriter {
public:
    void write(std::string_view text) override {
        std::cout << text << '\n';
    }
};

class ReportService {
    IWriter& writer;
public:
    explicit ReportService(IWriter& output) : writer(output) {}
    void publish() { writer.write("Report generated"); }
};

int main() {
    ConsoleWriter writer;
    ReportService reports(writer);
    reports.publish();
}
```

실행 결과: `Report generated`. ReportService는 ConsoleWriter가 아니라 IWriter에 의존합니다. 같은 계약의 FileWriter, 테스트용 FakeWriter를 만든다면 ReportService를 수정하지 않고 출력 대상을 바꿀 수 있습니다.

## 실제 사례와 설계 기준

외부 파일 저장이나 결제 API처럼 구현이 바뀔 수 있는 기능에는 인터페이스를 이용하면 단위 테스트에서 외부 요청을 실제로 보내지 않아도 됩니다. 반대로 단순한 계산 로직을 모든 클래스마다 인터페이스로 감싸면 코드 구조만 복잡해질 수 있습니다. 교체 가능성, 테스트 편의성, 의존성 관리라는 목적이 있는지 먼저 판단합니다.

- `override`는 파생 클래스의 시그니처가 기반 함수와 일치하는지 컴파일러가 검사하도록 합니다.
- 참조를 저장하는 경우 대상 객체의 수명이 서비스보다 길어야 합니다.
- 소유권이 필요한 경우 스마트 포인터를 검토하고, 단순한 일시 접근에는 참조를 사용할 수 있습니다.
- 가상 함수 호출은 런타임 다형성을 제공하지만 템플릿을 이용한 정적 다형성도 설계에 따라 고려합니다.

관련 글: [C# Interface](/c%20sharp/interface/).

[Top](#){: .btn .btn--primary }{: .align-right}
