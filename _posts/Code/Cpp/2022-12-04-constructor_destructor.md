---
title:  "[C++] 생성자와 소멸자"
excerpt: Constructor Destructor

categories:
  - Cpp
tags:
  - [Cpp, C++, Constructor, Destructor, 생성자, 소멸자]

toc: true
toc_sticky: true
 
date: 2022-08-13
last_modified_at: 2027-01-02 04:40:00 +0900
---

## 생성자와 소멸자란?
---

### 생성자
객체가 생성될 때 자동으로 호출되는 멤버 함수로, 일반적으로 클래스내 멤버 변수의 초기화 또는 필요한 설정을 할 경우 사용됩니다. <br> 

생성자 규칙
1. 생성자 이름은 클래스와 이름이 같아야 한다.
2. 생성자는 리턴 타입이 없다. (void도 아니다)

<br>

### 소멸자
소멸자는 객체가 소멸될 때 자동으로 실행되는 클래스의 멤버 함수입니다. <br>
생성자는 클래스의 초기화를 돕도록 설계됐지만 소멸자는 청소를 돕도록 설계되었습니다. <br>
일반적인 클래스의 소멸자는 객체의 수명이 끝날 때 호출됩니다. 자원 소유권을 올바르게 표현해야 정리도 보장됩니다. C++20의 제약된 prospective destructor 등 세부 규칙이 있으나 여기서는 일반적인 클래스를 다룹니다.<br>

1. 소멸자 이름은 클래스 이름과 같아야 하고 앞에 ~를 달아야 한다.
2. 소멸자는 인수가 없다.
3. 소멸자는 반환 값이 없다.

![초기화와 정리는 RAII 및 역순 소멸 규칙을 따른다.](/assets/images/editorial/cpp-constructor_destructor-deep-dive.svg)

*초기화와 정리는 RAII 및 역순 소멸 규칙을 따른다.*

## 기본·매개변수·위임 생성자 예제

멤버 초기화 리스트는 생성자 본문에서 이미 초기화된 객체에 재할당하는 것과 다르다. const 멤버와 참조 멤버는 초기화 리스트가 필요하다. 멤버 초기화 순서는 리스트의 작성 순서가 아니라 선언 순서다.

~~~cpp
#include <iostream>
#include <string>
#include <utility>
#include <cassert>
class TestCpp {
    std::string name;
    int age;
public:
    TestCpp() : TestCpp("TestCpp", 22) {}
    explicit TestCpp(std::string n, int a = 22)
        : name(std::move(n)), age(a) {}
    void ShowInfo() const { std::cout << name << ": " << age << '\n'; }
    int Age() const { return age; }
    ~TestCpp() { std::cout << "destroy " << name << '\n'; }
};
int main() {
    TestCpp first;
    TestCpp second("Constructor");
    TestCpp third("Custom", 23);
    assert(first.Age()==22 && second.Age()==22 && third.Age()==23);
    first.ShowInfo(); second.ShowInfo(); third.ShowInfo();
}
~~~

출력은 TestCpp:22, Constructor:22, Custom:23 순서의 정보를 출력하고 소멸 메시지는 Custom, Constructor, TestCpp 역순이다. 문자열을 "NULL"로 바꾸거나 int에 NULL을 대입할 필요는 없다. std::string은 자동으로 내부 자원을 해제한다.

## RAII와 예외 안전성

~~~cpp
#include <cassert>
#include <memory>
#include <stdexcept>
struct Resource {
    inline static int alive=0;
    Resource(){ ++alive; }
    ~Resource(){ --alive; }
};
struct Owner {
    std::unique_ptr<Resource> resource=std::make_unique<Resource>();
    Owner(){ throw std::runtime_error("initialization failed"); }
};
int main() {
    try { Owner x; } catch(const std::runtime_error&) {}
    assert(Resource::alive==0);
}
~~~

Owner 생성자의 본문이 실패하면 Owner 자체의 소멸자는 호출되지 않지만 완전히 초기화된 멤버 resource의 소멸자는 호출된다. 이를 활용해 파일, 메모리, mutex 등을 RAII 객체로 관리한다. base pointer로 derived 객체를 삭제하려면 base에 적절한 virtual destructor를 정의한다. 소멸자에서 예외를 밖으로 전달하는 것은 스택 풀기 과정에서 terminate를 일으킬 수 있으므로 피한다. Rule of Zero는 표준 소유 객체를 사용하여 별도 복사·이동·소멸 함수를 작성하지 않아도 되는 설계를 뜻한다.

- [C++ draft class initialization](https://eel.is/c++draft/class.base.init)
- [C++ draft destructor](https://eel.is/c++draft/class.dtor)
