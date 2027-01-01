---
title: "[C++] RAII 자원 관리: 예외 발생 후에도 파일과 잠금을 안전하게 정리하는 방법"
excerpt: "RAII로 객체의 생명 주기와 파일 및 잠금 자원 해제를 연결하고, 생성자와 소멸자를 활용하는 C++ 실습입니다."
categories:
  - Cpp
tags:
  - C++
  - RAII
  - Resource Management
  - Exception Safety
  - Mutex
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /cpp/cpp-raii-resource-cleanup/
---

## 메모리 이외의 자원도 반드시 해제해야 한다

C++ 프로그램이 파일을 열거나 뮤텍스를 획득하면 사용을 마친 뒤 자원을 해제해야 합니다. 함수에서 중간에 반환하거나 예외가 발생하는 경우 해제 코드를 빠뜨리면 파일이 열린 채로 남거나 잠금 때문에 다른 작업이 대기할 수 있습니다.

**RAII(Resource Acquisition Is Initialization)**는 자원 획득을 객체의 초기화와 연계하고 객체의 소멸 과정에서 소유한 자원을 정리하는 방식입니다. 객체가 정상적인 스코프 이탈 또는 예외에 따른 스택 해제 과정으로 소멸하면 자원도 정리됩니다. 모든 반환 경로에 직접 해제 코드를 작성할 필요를 줄입니다.

## 1. 파일 출력 스트림과 RAII

다음 함수는 로컬 파일을 열고 데이터를 기록합니다. 객체가 스코프를 벗어나면 `std::ofstream`의 소멸자가 실행되며 파일에 연결된 자원이 정리됩니다.

```cpp
#include <fstream>
#include <stdexcept>

void write_report(const bool fail) {
    std::ofstream file("report.txt");
    if (!file) {
        throw std::runtime_error("Cannot open report");
    }

    file << "Report started\n";
    if (fail) {
        throw std::runtime_error("Report failed");
    }
    file << "Report completed\n";
    file.close();
    if (!file) {
        throw std::runtime_error("Write failed");
    }
}
```

예외가 발생했을 때도 열린 파일의 소유자는 스택 객체이므로 함수가 종료될 때 정리됩니다. 정상 경로에서는 명시적으로 `close()`를 호출하고 스트림 상태를 검사해 닫기 과정의 오류까지 확인합니다. 주의할 것은 RAII가 이미 작성된 데이터를 자동으로 원상 복구하거나 완전한 파일 저장을 보장하는 방식은 아니라는 점입니다. 파일 내용의 원자적 교체가 중요하면 임시 파일에 저장하고 결과를 검사한 뒤 교체하는 로직을 별도로 구성합니다.

## 2. 뮤텍스 잠금에 RAII 적용하기

두 스레드가 같은 데이터를 수정한다면 뮤텍스로 접근을 제한할 수 있습니다. 잠금과 해제를 직접 호출하면 예외 발생 경로에서 해제를 놓치기 쉽습니다. `std::lock_guard`는 생성 시 잠금을 획득하고 소멸 시 잠금을 해제합니다.

`main.cpp`:

```cpp
#include <iostream>
#include <mutex>
#include <stdexcept>

std::mutex counter_mutex;
int counter = 0;

void update(bool fail) {
    std::lock_guard<std::mutex> guard(counter_mutex);
    if (fail) {
        throw std::runtime_error("update failed");
    }
    ++counter;
}

int main() {
    try {
        update(true);
    } catch (const std::exception& e) {
        std::cout << e.what() << '\n';
    }
    update(false);
    std::cout << "counter = " << counter << '\n';
}
```

GCC 또는 Clang이 설치된 환경에서 실행합니다.

```bash
g++ -std=c++17 -pthread main.cpp -o app
./app
```

예상 출력:

```text
update failed
counter = 1
```

첫 번째 호출에서 예외가 발생하지만 잠금 객체가 소멸하면서 뮤텍스가 해제됩니다. 두 번째 호출은 다시 잠금을 획득하고 값을 증가시킬 수 있습니다. 예제에서 `counter` 확인은 두 함수 호출이 모두 끝난 뒤 동일 스레드에서 진행합니다. 여러 스레드가 실제로 값을 동시에 읽고 변경하는 경우 읽는 경로에도 적절한 동기화가 필요합니다.

## 3. 표준 RAII 객체를 먼저 검토하기

| 자원 | RAII 적용 방법 |
| --- | --- |
| 동적 메모리 | std::unique_ptr, std::vector |
| 파일 스트림 | std::ifstream, std::ofstream |
| 뮤텍스 잠금 | std::lock_guard, std::unique_lock |

직접 자원 관리 클래스를 만들 경우 복사와 이동 시 소유권이 어떻게 이전되는지 정의해야 합니다. 양쪽 객체가 같은 자원을 소유하면 이중 해제가 발생할 수 있습니다. 가능하면 표준 라이브러리의 소유권 관리 객체를 먼저 사용합니다. 또 강제 종료나 프로세스 충돌 등의 모든 상황에서 소멸자 실행이 보장되는 것은 아니므로 외부에 저장한 데이터의 복구는 별도로 설계합니다.

## 핵심 정리

RAII의 핵심은 자원 해제를 호출자의 기억에 의존하지 않고 객체의 생명 주기에 연결하는 것입니다. 스마트 포인터뿐 아니라 파일과 잠금 등 다양한 자원에 적용할 수 있으며, 사용한 자원의 상태를 언제까지 유지해야 하는지 판단해서 스코프를 최소화하는 것이 좋습니다.


## C API 핸들과 사용자 정의 deleter

![C API 핸들과 사용자 정의 deleter](/assets/images/editorial/cpp-cpp-raii-resource-cleanup-deep-dive.svg)

표준 스트림 외에도 FILE*나 운영체제 핸들을 관리해야 할 때 소유권과 해제 함수를 묶을 수 있습니다. C++17 unique_ptr의 사용자 정의 deleter는 delete 대신 지정된 C API를 호출합니다.

~~~cpp
#include <cassert>
#include <cstdio>
#include <memory>
#include <stdexcept>
struct HandleCloser {
    int* closes;
    void operator()(std::FILE* f) const noexcept {
        std::fclose(f); ++*closes;
    }
};
using File=std::unique_ptr<std::FILE,HandleCloser>;
void save(int& closes,bool fail){
    File f(std::tmpfile(),HandleCloser{&closes});
    if(!f) throw std::runtime_error("open failed");
    if(fail) throw std::runtime_error("write failed");
    if(std::fputs("report",f.get())<0) throw std::runtime_error("write failed");
}
int main() {
    int closes=0;
    try { save(closes,true); } catch(const std::runtime_error&) {}
    assert(closes==1);
    save(closes,false);
    assert(closes==2);
}
~~~

임시 파일이 열리는 환경에서 예외와 정상 종료 모두 close 횟수가 1씩 증가합니다. 예제의 deleter는 noexcept이며 fclose 결과를 기록하지 않는 학습용입니다. 실제 저장 성공을 보장하려면 flush/close 오류를 정상 경로에서 검사하고, 소멸자에서 예외를 던지지 않습니다. 여러 자원 획득 중 두 번째가 실패해도 먼저 초기화된 멤버들이 역순으로 정리됩니다. 파일 일관성은 임시 파일·동일 파일시스템 교체·필요한 fsync 정책을 따로 설계하며 프로세스 강제 종료에서는 소멸자가 항상 호출되지 않습니다. 단순한 소유권 타입은 기본 이동 동작과 복사 금지로 이중 해제를 방지합니다.

### 참고 자료

- [C++ Core Guidelines: R.1 Manage resources automatically using resource handles and RAII](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#Rr-raii)
- [C++ Working Draft: class destructors](https://eel.is/c++draft/class.dtor)

[Top](#){: .btn .btn--primary }{: .align-right}
