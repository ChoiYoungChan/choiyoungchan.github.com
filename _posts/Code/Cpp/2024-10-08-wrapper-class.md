---
title:  "[C++] Wrapper Class"
excerpt: Wrapper Class in C++

categories:
  - Cpp
tags:
  - [Programming, c++, Wrapper, Cpp]

toc: true
toc_sticky: true
 
date: 2024-10-08
last_modified_at: 2027-01-02
---

## Wrapper 클래스: 잘못된 값이 객체 안에 들어오지 않도록

기본 타입을 감싼다는 것은 단순한 getter/setter 이상입니다. 객체의 불변 조건, 즉 언제나 참이어야 하는 규칙을 생성·수정·입력 연산에서 동일하게 유지할 수 있습니다. 예를 들어 수량은 음수가 될 수 없고 덧셈 오버플로도 허용하지 않는다고 가정합니다.

![Wrapper의 검증 경계와 불변 조건](/assets/images/editorial/cpp-wrapper-class.svg)

## 생성자와 연산자를 모두 검증하는 예제

~~~cpp
#include <cassert>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>

class Quantity {
    int value_;
public:
    explicit Quantity(int value=0) : value_(value) {
        if (value < 0) throw std::invalid_argument("negative");
    }
    int get() const { return value_; }
    Quantity operator+(const Quantity& other) const {
        if (other.value_ > std::numeric_limits<int>::max() - value_)
            throw std::overflow_error("quantity overflow");
        return Quantity(value_ + other.value_);
    }
    friend std::ostream& operator<<(std::ostream& os,const Quantity& q) {
        return os << q.value_;
    }
    friend std::istream& operator>>(std::istream& is,Quantity& q) {
        int candidate;
        if (is >> candidate) {
            if (candidate < 0) is.setstate(std::ios::failbit);
            else q.value_ = candidate;
        }
        return is;
    }
};

int main() {
    Quantity a(10), b(20);
    assert((a+b).get()==30);
    std::istringstream invalid("-5");
    invalid >> a;
    assert(invalid.fail() && a.get()==10);
    try {
        Quantity bad(-1);
        assert(false);
    } catch (const std::invalid_argument&) {}
    try {
        Quantity max(std::numeric_limits<int>::max());
        auto bad=max+Quantity(1);
        (void)bad;
        assert(false);
    } catch(const std::overflow_error&) {}
}
~~~

유효하지 않은 값은 생성 시 거부하고 입력 실패 시 기존 객체를 보존합니다. 덧셈 전에 범위를 검사하므로 signed overflow의 정의되지 않은 동작도 피합니다. explicit은 정수를 암묵적으로 Quantity로 변환하지 못하게 합니다.

## Wrapper와 Adapter, RAII의 차이

| 용도 | 핵심 |
|---|---|
| 값 Wrapper | 타입·단위·값의 제약을 표현 |
| Adapter | 기존 API를 필요한 인터페이스로 변환 |
| RAII Wrapper | 자원 획득 및 해제 수명을 객체로 관리 |
| Decorator | 기존 동작을 감싸 추가 기능 제공 |

프로젝트에서 정수로 처리하는 재고 수량과 가격을 별도 타입으로 만들면 두 값을 실수로 섞는 문제를 컴파일 단계에서 줄일 수 있습니다. 모든 값에 무조건 wrapper를 만들 필요는 없지만, 단위 혼동이나 유효성 위반이 큰 비용으로 이어지는 경계에서 효과적입니다.

[Top](#){: .btn .btn--primary }{: .align-right}
