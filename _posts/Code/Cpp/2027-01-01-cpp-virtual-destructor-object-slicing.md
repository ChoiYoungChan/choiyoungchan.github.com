---
title: "[C++] 가상 소멸자와 Object Slicing: 다형적 객체를 올바르게 다루기"
excerpt: "기반 클래스 포인터를 통한 삭제, virtual destructor, 값 전달에서의 slicing과 unique_ptr 컨테이너 활용을 검증합니다."
categories:
  - Cpp
tags:
  - C++
  - Polymorphism
  - Virtual Destructor
  - Object Slicing
  - Unique Pointer
toc: true
toc_sticky: true
date: 2027-01-01 01:04:57 +0900
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /cpp/cpp-virtual-destructor-object-slicing/
---

## 파생 클래스의 객체를 기반 클래스 타입으로 다룰 때

객체 지향 C++에서는 기반 클래스의 인터페이스를 통해 여러 파생 클래스를 사용할 수 있다. 하지만 객체의 동적 타입과 실제 저장·삭제 방법을 구분하지 않으면 파생 객체의 동작이 사라지거나 잘못 삭제할 수 있다.

## 1. 가상 함수와 소멸자

```cpp
#include <iostream>
#include <memory>

struct Task {
    virtual ~Task() = default;
    virtual void run() const = 0;
};

struct ReportTask : Task {
    ~ReportTask() override {
        std::cout << "ReportTask destroyed\n";
    }

    void run() const override {
        std::cout << "report\n";
    }
};

int main() {
    std::unique_ptr<Task> task = std::make_unique<ReportTask>();
    task->run();
}
```

unique_ptr<Task>가 소멸하면 기반 클래스 포인터를 통해 객체를 삭제하는 경로를 사용한다. Task의 소멸자가 virtual이므로 파생 클래스의 소멸자도 올바른 순서로 실행된다.

기반 클래스의 소멸자가 virtual이 아니면서 파생 객체를 기반 클래스 포인터로 삭제하면 일반적인 delete 경로에서는 정의되지 않은 동작이다. 스마트 포인터를 사용한다고 삭제 계약이 자동으로 올바르지는 않다.

## 2. Object Slicing

다음은 추상 클래스가 아닌 별도 예제이다.

```cpp
#include <cassert>
#include <string_view>

struct Base {
    virtual ~Base() = default;
    virtual std::string_view kind() const { return "base"; }
};
struct Derived : Base {
    std::string_view kind() const override { return "derived"; }
};

int main() {
    Derived d;
    Base sliced = d;
    const Base& ref = d;
    assert(sliced.kind() == "base");
    assert(ref.kind() == "derived");
}
```

값으로 복사한 sliced는 기반 클래스의 부분만 초기화된 실제 Base 객체다. 파생 타입의 동적 동작이 남아 있다고 생각하면 안 된다. 참조를 이용하면 원본 객체의 타입에 따른 가상 함수 호출을 유지할 수 있다.

## 3. 다형적 컨테이너

여러 종류의 작업을 저장해야 한다면 다음처럼 소유권을 나타낼 수 있다.

```cpp
std::vector<std::unique_ptr<Task>> tasks;
tasks.push_back(std::make_unique<ReportTask>());
for (const auto& task : tasks) task->run();
```

위 코드에는 vector 헤더와 첫 번째 예제의 타입 정의가 필요하다. 소유권을 갖지 않는다면 수명이 보장된 참조 또는 포인터 컬렉션을 검토한다. 여러 객체가 공동으로 수명을 소유해야 할 때만 shared_ptr의 계약이 적합할 수 있다.

가상 함수를 제공하지만 외부에서 소유권을 받아 삭제하는 것을 허용하지 않으려는 기반 클래스는 protected non-virtual destructor를 고려할 수 있다. 소멸자의 접근성과 삭제 경로가 일치해야 한다.

## 4. 검증

- 각 파생 타입의 run 및 소멸 흐름을 로그 또는 테스트 카운터로 검사.
- 값을 받는 함수에서 기반 클래스로 복사되어 slicing이 발생하는지 확인.
- 컬렉션의 삭제 및 이동 시 객체가 한 번만 소멸하는지 검사.
- AddressSanitizer와 컴파일러 경고를 이용해 수명 문제를 점검하되 진단에만 의존하지 않는다.



![C++ 객체 소유 — unique_ptr<Job> — move: 소유권 이전 — 소멸자 1회 실행](/assets/images/editorial/cpp-virtual-destructor-object-slicing-deep-dive.svg)

*C++ 객체 소유 개념도 (설명용).*

## 5. 소유권이 있는 객체와 참조의 차이를 테스트한다

작업 큐에서 파생 클래스의 파일 핸들 같은 리소스는 정확히 한 번만 정리되어야 한다. 출력 문자열뿐 아니라 정리 횟수를 검증하면 회귀 테스트에 활용할 수 있다.

~~~cpp
#include <cassert>
#include <memory>
#include <vector>

struct Job {
    virtual ~Job()=default;
    virtual int execute() const=0;
};
struct ImportJob final : Job {
    int& destroyed;
    explicit ImportJob(int& d):destroyed(d){}
    ~ImportJob() override { ++destroyed; }
    int execute() const override { return 42; }
};
int main() {
    int count=0;
    {
        std::vector<std::unique_ptr<Job>> jobs;
        jobs.push_back(std::make_unique<ImportJob>(count));
        assert(jobs[0]->execute()==42);
        auto handle=std::move(jobs[0]);
        assert(!jobs[0] && handle->execute()==42);
        jobs.clear();
        assert(count==0);
    }
    assert(count==1);
}
~~~

unique_ptr을 이동하면 원소의 소유권만 바뀐다. jobs.clear는 빈 unique_ptr을 제거하며 handle 소멸 시 실제 파생 객체가 정리된다. 객체 자체를 동적으로 복제하는 기능이 필요하면 각 파생 타입이 자신의 동적 타입을 보존하는 virtual clone을 구현할 수 있다.

## 6. 인터페이스의 삭제 계약

공개 가상 소멸자와 보호 비가상 소멸자의 차이는 기반 포인터 삭제 허용 여부다. 다형적 소유 컨테이너는 보통 전자를 선택한다. 소유권이 없는 레퍼런스 컬렉션은 참조 대상의 수명이 모든 사용보다 길어야 한다. 값 의미론이 필요한 경우 std::variant처럼 타입 집합을 명시할 수 있는 대안을 평가하자.

## 참고 자료

- [C++ 표준 초안: Destructors](https://eel.is/c++draft/class.dtor)
- [C++ 표준 초안: Delete expression](https://eel.is/c++draft/expr.delete)
- [C++ Core Guidelines: 클래스 계층 구조와 소멸자](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#c35-a-base-class-destructor-should-be-either-public-and-virtual-or-protected-and-non-virtual)
