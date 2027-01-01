---
title:  "[C++] 스마트 포인터"
excerpt: 스마트 포인터란

categories:
  - Cpp
tags:
  - [Cpp, C++, 스마트 포인터, smart pointer, pointer]

toc: true
toc_sticky: true
 
date: 2022-12-13
last_modified_at: 2027-01-02
---

## 스마트 포인터란?
---
간단히 말하면 포인터 처럼 사용하는 클래스 템플릿으로 메모리를 자동으로 해제해주는 기능이 스마트 포인터 입니다.<br>
다른 매니지드 언어의 경우 garbage collector등을 통해 메모리를 관리 하지만 c++는 언매니지드 언어 즉, 사용자가 스스로 메모리를 할당 해제를 통해 관리를 해야만 합니다.<br>
할당받은 메모리를  해제하지 않을 경우 프로그램은 계속 사용하고 있는 메모리라고 인지하여 해당 메모리를 사용하지 않는 메모리 누수가 발생합니다. <br>이를 방지 하기 위해 스마트 포인터를 이용하여 메모리를 자동으로 해제해 메모리 누수를 방지합니다.<br>

종류로는 아래의 3가지가 있습니다.
* shared_ptr
* unique_ptr
* weak_ptr

### shared_ptr
---
shared_ptr은 어떤 하나의 객체를 참조하는 스마트 포인터의 개수를 참조하는 스마트 포인터입니다. <br>
이렇게 참조하고 있는 스마트 포인터의 개수를 reference count라고 하는데, 해당 메모리를 참조하는 포인터가 몇개인지 나타내는 값으로 shared_ptr가 추가될때 1씩 증가하고 수명이 다하면 1씩 감소하는 방식입니다. <br>

마지막 소유 shared_ptr이 파괴되거나 reset되어 강한 참조 카운트가 0이 되면 관리 객체가 소멸합니다. main() 종료 자체가 조건은 아니며, 순환 참조나 다른 소유자가 남아 있다면 해당 시점에 소멸하지 않을 수 있습니다. <br>

아래와 같이 make_shared() 함수를 이용하여 인스턴스 생성을 할 수 있습니다.  <br>

여기서, make_shared() 함수는 전달받은 인수를 사용하여 지정된 객체를 생성하고 생성된 객체를 참조하는 shared_ptr을 반환하기 때문에 해당 함수를 사용하면 shared_ptr 객체를 예외발생에 대해 안전하게 생성할 수 있습니다. <br>

```c++
shared_ptr<객체> 스마트 포인터명(new 객체);
shared_ptr<객체> 스마트 포인터명 = make_shared<객체>(인수);
```
<br>

### unique_ptr
---
unique_ptr은 shared_ptr와 달리 하나의 unique_ptr만 객체를 소유하도록 합니다. <br>
unique_ptr에는 공유 소유권을 위한 참조 카운트가 없습니다. 복사는 불가능하며 이동(std::move)으로 소유권을 이전할 수 있습니다. make_shared()함수 처럼 make_unique()함수를 사용하여 안전하게 인스턴스를 생성할 수 있습니다. <br>

```c++
unique_ptr<객체> 스마트 포인터명(new 객체);
unique_ptr<객체> 스마트 포인터명 = make_unique<객체>(인수);;
```
<br>

### weak_ptr
---
weak_ptr은 하나 이상의 shared_ptr가 가리키는 객체를 참조할수 있지만 reference count를 늘리지않는 스마트 포인터입니다. <br>
shared_ptr을 사용할때 발생할 수 있는 문제를 해결하기 위해 사용됩니다. <br>

shared_ptr은 하나의 객체를 여러 스마트 포인터가 가리키고 reference count를 통해 동작하는데 만약 서로가 서로를 가리키는 shared_ptr을 가지게 되면 reference count가 0이 될 수가 없어 메모리가 해제되지 않는 순환 참조(circular reference)가 발생하게 됩니다. <br>
weak_ptr은 이러한 순환 참조를 제거하기 위해 사용됩니다. <br>

```c++
shared_ptr<객체> lockedPtr = weak_f.lock();
```
<br>

## 예제
---

### shared_ptr
---

```c++
#include <iostream>
#include <memory>
#include <string>

int main()
{
    // int형
    std::shared_ptr<int> shared_test_01(new int(15));
    std::shared_ptr<int> shared_test_02 = std::make_shared<int>(13);

    // string형 
    std::shared_ptr<std::string> shared_test_string_01(new std::string("shareded_ptr"));
    std::shared_ptr<std::string> shared_test_string_02 = std::make_shared<std::string>("Test");

    std::cout << *shared_test_01 << " : " << *shared_test_02 << std::endl;
    std::cout << *shared_test_string_01 << " : " << *shared_test_string_02 << std::endl;

    return 0;
}
```
<br>

### unique_ptr
---

```c++
#include <iostream>
#include <memory>

class TestCpp {
    std::unique_ptr<int[]> data;

public:
    // Constructor
    TestCpp()
    {
        std::cout << "생성" << std::endl;
        data = std::make_unique<int[]>(100);
    }

    void some() 
    {
        std::cout << "일반 포인터와 동일하게 사용" << std::endl;
    }

    // Destructor
    ~TestCpp() 
    {
        std::cout << "해제" << std::endl;
        // unique_ptr 배열이 자동 해제됩니다.
    }
};

void TestPtr()
{
    std::unique_ptr<TestCpp> _uniquePtr(new TestCpp());
    _uniquePtr->some();
}

int main()
{
    TestPtr();
}
```
<br>

### weak_ptr
---

weak_ptr는 shared_ptr의 관리 객체를 소유하지 않는 관찰자입니다. 객체의 수명이 끝났을 수도 있으므로 직접 역참조할 수 없습니다. lock()으로 일시적인 shared_ptr을 얻고 null 여부를 검사합니다. <br>

```c++
#include <iostream>
#include <memory>
#include <string>

int main()
{
    std::shared_ptr<std::string> sharedptr_test(new std::string("weak_ptr Test")); // reference count = 1
    std::weak_ptr<std::string> weakptr_test = sharedptr_test; // reference count = 1

    std::cout << "shared_ptr : " << *sharedptr_test << " is in shared" << std::endl;
    
    {
        auto temp = weakptr_test.lock(); // reference count = 2
        std::cout << "weak_ptr : " << *temp << std::endl;
    } // 이 closure를 벗어나면서 temp는 해제된다. reference count = 1

    sharedptr_test.reset(); // reference count = 0

    return 0;
}
```
<br>


<br>

## 소유권 선택과 만료 처리

기본적으로 단일 소유권은 unique_ptr, 실제로 수명을 공동 관리하는 경우에만 shared_ptr, 관찰만 하는 경우 weak_ptr을 선택합니다. 원시 포인터 하나로 서로 독립적인 shared_ptr을 두 번 만들면 이중 해제가 발생할 수 있으므로, 소유권은 기존 shared_ptr을 복사하여 공유합니다.

```cpp
#include <memory>
#include <cassert>

int main() {
    auto owner = std::make_shared<int>(42);
    std::weak_ptr<int> observer = owner;
    if (auto current = observer.lock()) {
        assert(*current == 42);
    }
    owner.reset();
    assert(!observer.lock());
}
```

shared_ptr의 참조 카운트가 스레드 안전하게 관리되더라도 관리 대상 객체 자체가 자동으로 스레드 안전해지는 것은 아닙니다.

참고: [C++ Core Guidelines: resource management](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-resource)

## 실무 예제: 부모와 자식이 서로 참조할 때

공유 소유권만 사용하면 순환 참조로 객체가 소멸하지 않을 수 있다. 소유 방향은 부모에서 자식으로 두고 자식의 부모 참조는 약한 참조로 표현한다. 아래 예제는 부모와 자식의 destructor 호출 수를 확인한다.

![순환 의존성과 소유권](/assets/images/editorial/cpp-smart-pointer-deep-dive.svg)

*Parent owns Child → Child observes Parent → 소유자 종료 → 둘 다 소멸*

~~~cpp
#include <memory>
#include <cassert>
struct Child;
struct Parent {
    static int destroyed;
    std::shared_ptr<Child> child;
    ~Parent(){++destroyed;}
};
struct Child {
    static int destroyed;
    std::weak_ptr<Parent> parent;
    ~Child(){++destroyed;}
};
int Parent::destroyed=0;
int Child::destroyed=0;
int main() {
    std::weak_ptr<Child> observation;
    {
        auto p=std::make_shared<Parent>();
        p->child=std::make_shared<Child>();
        p->child->parent=p;
        observation=p->child;
        assert(p->child->parent.lock()==p);
    }
    assert(observation.expired());
    assert(Parent::destroyed==1 && Child::destroyed==1);
}
~~~

소유자가 단 하나라면 부모의 unique_ptr<Child>와 비소유 참조를 고려한다. weak_ptr은 shared_ptr 소유 대상에만 사용한다. 외부 콜백에서 객체 수명을 연장할 필요가 없다면 weak_ptr을 캡처하고 lock 결과가 존재할 때만 사용한다. 단순 값 배열은 std::vector나 std::array로 관리하는 편이 낫고, 원래 예제처럼 raw 배열을 소유하는 클래스를 복사 가능하게 두면 이중 delete 위험이 있다.


[Top](#){: .btn .btn--primary }{: .align-right}
