---
title: "C++20 std::jthread와 stop_token: 종료 가능한 백그라운드 작업"
excerpt: "자동 join과 협력적 취소, stop_token을 받는 대기를 실제 예제로 설명합니다."
categories:
  - "Cpp"
tags:
  - "C++"
  - "C++20"
  - "jthread"
  - "stop_token"
  - "Concurrency"
toc: true
toc_sticky: true
date: 2027-01-01 12:30:20 +0900
last_modified_at: 2027-01-02
permalink: /cpp/cpp20-jthread-cooperative-cancellation/
---

## 앱을 종료해도 작업 스레드가 끝나지 않는 이유

백그라운드에서 작업을 기다리는 스레드가 있다면 종료 버튼을 누른 후에도 대기가 계속될 수 있다. std::thread는 join 또는 detach를 직접 관리해야 하고, join은 작업 스레드가 끝날 때까지 대기한다. C++20의 std::jthread는 join 가능한 상태로 소멸할 때 종료를 요청하고 join한다.

## 1. 종료 요청을 인식하는 대기

std::stop_token을 받는 worker와 condition_variable_any의 stop-aware wait를 사용한다.

```cpp
#include <condition_variable>
#include <iostream>
#include <mutex>
#include <thread>

int main() {
    std::mutex mutex;
    std::condition_variable_any cv;
    bool ready = false;

    std::jthread worker([&](std::stop_token token) {
        std::unique_lock lock(mutex);
        bool available = cv.wait(lock, token, [&] {
            return ready;
        });
        if (!available) {
            std::cout << "stop requested\n";
            return;
        }
        std::cout << "work ready\n";
    });

    worker.request_stop();
    worker.join();
}
```

C++20을 지원하는 컴파일러에서 `g++ -std=c++20 -pthread demo.cpp -o demo`로 빌드한다. 예제는 ready를 변경하지 않으므로 종료 요청을 받아 `stop requested`를 출력하고 정상 종료한다. 시스템 스케줄에 따라 요청이 먼저 도착하더라도 wait가 stop 상태를 확인한다.

## 2. 종료 요청은 강제 종료가 아니다

stop_token은 작업에 종료 의사를 전달한다. 함수 내부에서 요청을 확인하지 않거나 중단 불가능한 blocking I/O에 갇혀 있다면 jthread의 소멸도 오래 걸릴 수 있다. 주기적인 취소 확인, 적절한 I/O 제한시간 또는 중단 가능한 API가 필요하다.

## 3. 자원 생명주기와 잠금

위 예제는 mutex, cv, ready를 worker보다 먼저 선언한다. 역순 소멸 때문에 worker가 먼저 끝나고 참조하는 변수가 나중에 파괴된다. 소유 객체가 스레드 종료를 기다리는 동안 worker가 필요로 하는 mutex를 쥐고 있으면 교착될 수 있다. 종료 경로를 설계할 때는 작업 시작과 정상 완료뿐 아니라 취소가 대기 이전·대기 중·처리 중 발생하는 경우도 시험한다.

## 참고 자료

- [WG21 P0660R10: Stop Token and Joining Thread](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2019/p0660r10.pdf)

## 작업 큐로 확장: 취소와 완료의 차이

![작업 완료와 취소가 경쟁할 때의 상태 흐름](/assets/images/editorial/cpp-jthread-cancel.svg)

예제에서는 stop 요청이 도착하면 즉시 대기를 빠져나옵니다. 실제 작업 큐는 종료 요청 후 아직 대기 중인 작업을 비울지, 폐기할지를 먼저 결정해야 합니다. 아래는 종료 시 대기 작업을 처리하지 않는 정책의 축소 예제입니다.

~~~cpp
#include <condition_variable>
#include <mutex>
#include <thread>
#include <queue>
#include <iostream>
int main() {
    std::mutex m;
    std::condition_variable_any cv;
    std::queue<int> jobs;
    std::jthread worker([&](std::stop_token stop) {
        for (;;) {
            int item;
            {
                std::unique_lock lk(m);
                cv.wait(lk, stop, [&]{return !jobs.empty();});
                if (stop.stop_requested()) return;
                item = jobs.front(); jobs.pop();
            }
            std::cout << item << '\n';
        }
    });
    {
        std::lock_guard lk(m);
        jobs.push(1);
    }
    cv.notify_one();
    worker.request_stop();
    worker.join();
}
~~~

스케줄에 따라 1을 출력하거나 출력하지 않을 수 있습니다. 이는 오류가 아니라 선택한 취소 정책입니다. 완료 보장이 필요한 업로드·DB 작업이라면 작업별 성공 영수증과 재시도 정책을 별도로 두고, 종료 때 drain을 명시적으로 구현해야 합니다. stop 요청 후 작업이 다시 큐에 들어가지 않도록 생산자 수명도 통제하세요.

검증 시 취소 이전/이후에 enqueue, stop 상태에서 즉시 대기 진입, 처리 중 stop, 예외 발생을 각각 테스트합니다. jthread가 소멸하면서 join한다는 사실이 사용자 작업의 완료를 보장하는 것은 아닙니다.

[Top](#){: .btn .btn--primary }{: .align-right}
