---
title:  "[C++] C++에서 사용하는 중첩 클래스"
excerpt: Nested class in C++

categories:
  - Cpp
tags:
  - [C++, Nested class, 중첩 클래스]

toc: true
toc_sticky: true
 
date: 2022-12-22
last_modified_at: 2027-01-02
---

## 중첩 클래스가 필요한 상황

파일 파서의 토큰, 컨테이너의 반복자, 세션의 통계처럼 바깥 클래스와 함께 의미가 정해지는 작은 타입은 별도 전역 이름을 만들기보다 중첩 클래스로 표현할 수 있습니다. 중첩은 이름의 범위를 제한하는 기능이며 객체의 소유 관계나 수명을 자동으로 정하지는 않습니다.

![중첩 클래스의 접근 구조](/assets/images/editorial/cpp-nested-class.svg)

## 접근 제어와 정규화된 이름

class 내부에서 선언하면 기본 접근 지정자는 private입니다. public인 중첩 타입은 외부에서 `Outer::Inner`로 선언할 수 있습니다. 중첩 클래스는 바깥 클래스의 private 멤버에 접근할 권한이 있지만, 비정적 멤버를 읽으려면 바깥 객체가 필요합니다. 반대로 바깥 클래스가 중첩 클래스의 private 멤버를 특별히 접근할 수 있는 것은 아닙니다.

## 예제: 파서의 결과와 내부 구현 분리

~~~cpp
#include <cassert>
#include <string>

class Parser {
    int offset_ = 10;
    class Cursor {
    public:
        int position(const Parser& p) const { return p.offset_; }
    };
public:
    struct Result {
        int start;
        std::string token;
    };
    Result parse(std::string text) const {
        return Result{Cursor{}.position(*this), text};
    }
};

int main() {
    Parser p;
    Parser::Result r = p.parse("hello");
    assert(r.start == 10 && r.token == "hello");
    // Parser::Cursor c; // private이므로 컴파일 오류
}
~~~

C++17 이상에서 실행하면 assertion 실패 없이 종료됩니다. Cursor가 Parser의 멤버에 접근하더라도 Parse 객체가 자동 생성되는 것은 아닙니다. Result는 값으로 반환되므로 Parser가 소멸한 다음에도 자기 문자열을 소유합니다.

## 실제 설계에서 선택 기준

| 상황 | 선택 |
|---|---|
| 외부 공개 결과에 불과한 작은 타입 | public nested struct |
| 클래스의 구현 세부 사항 | private nested class |
| 여러 모듈이 독립적으로 사용해야 함 | 별도 namespace의 타입 |
| 바깥 객체의 상태를 조작 | 명시적 참조를 전달하고 수명 확인 |

참조를 멤버로 저장하는 Cursor라면 Parser보다 오래 살아서는 안 됩니다. 다른 프로젝트에서 재사용할 가능성이 높다면 중첩을 과도하게 쓰지 않고 독립적인 타입으로 분리하세요. C#의 비교: [중첩 클래스](/c%20sharp/nested-class/).

[Top](#){: .btn .btn--primary }{: .align-right}
