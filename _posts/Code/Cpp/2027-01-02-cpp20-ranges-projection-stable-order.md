---
title: "[C++] C++20 Ranges의 Projection: 구조체 정렬과 안정적인 이진 검색"
excerpt: "구조체를 멤버 기준으로 정렬하는 범위 알고리즘의 projection, stable_sort와 lower_bound의 사전조건을 실습한다."
description: "구조체를 멤버 기준으로 정렬하는 범위 알고리즘의 projection, stable_sort와 lower_bound의 사전조건을 실습한다."
categories:
  - "Cpp"
tags:
  - "C++20"
  - "Ranges"
  - "Sorting"
  - "Projection"
  - "STL"
toc: true
toc_sticky: true
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /cpp/cpp20-ranges-projection-stable-order/
---

배치 작업을 우선순위로 정렬할 때 객체 전체를 비교하는 연산자를 작성하면 다른 문맥의 정렬 정책과 충돌하기 쉽다. 파일 내보내기는 우선순위로, 로그 화면은 이름으로 정렬할 수 있다. 객체가 어떤 기준에서도 고정된 순서를 가질 필요는 없다.

![구조체를 멤버 기준으로 정렬하는 범위 알고리즘의 projection, stable_sort와 lower_bound의 사전조건을 실습한다.](/assets/images/coding/2027-01-02-cpp20-ranges-projection-stable-order-ko.svg)

## 1. Projection과 비교 함수의 역할

Projection은 비교 직전에 객체에서 키를 추출한다. p(x)=x.priority 라고 두면 비교는 comp(p(a), p(b))이다. 멤버 포인터 &Task::priority를 넘길 수 있고, 멤버 여러 개를 조합해야 하면 람다에서 튜플을 반환해도 된다. 비교자는 엄격 약순서(strict weak ordering)를 만족해야 한다. <=를 넘기면 같은 두 원소가 서로보다 작다고 평가될 수 있으므로 잘못된 비교다.

stable_sort는 동등한 키의 입력 순서를 보존한다. 일반 ranges::sort는 그 순서를 보장하지 않는다. 키가 p로 동일할 때에도 입력 순서를 보존해야 하는 대기열이라면 안정 정렬을 사용한다.

## 2. 재현 가능한 예제 (C++20)

priority가 작은 작업을 먼저 실행하며, 동일 우선순위는 접수 순서 그대로 유지한다. g++ -std=c++20 main.cpp -o demo로 빌드할 수 있다.

```cpp
#include <algorithm>
#include <cassert>
#include <iostream>
#include <ranges>
#include <string>
#include <vector>

struct Task {
    int priority;
    std::string name;
};

int main() {
    std::vector<Task> jobs{ {3, "export"}, {1, "parse"},
                           {3, "notify"}, {2, "validate"}};

    std::ranges::stable_sort(jobs, std::ranges::less{},
                             &Task::priority);

    auto it = std::ranges::lower_bound(jobs, 3,
                                      std::ranges::less{},
                                      &Task::priority);
    assert(it != jobs.end() && it->priority == 3);
    assert(it->name == "export"); // equal priorities retain order
    for (const auto& job : jobs)
        std::cout << job.name << ' ';
    std::cout << '\n';
}
```

**예상 출력**

```text
parse validate export notify
```

## 3. 정렬과 검색의 사전조건

lower_bound는 찾으려는 키보다 작지 않은 첫 위치를 반환하지만, 검색하는 범위가 해당 비교 기준에 대해 partition 되어 있어야 한다. 보통 같은 comparator와 projection으로 미리 정렬한다. 탐색 결과가 end가 아니더라도 정확히 키가 같은지는 별개로 검사한다. 리스트 전체를 이름으로 정렬한 뒤 priority로 이진 검색하는 것은 이 조건을 어긴다.

비교 횟수는 ranges::sort의 경우 O(n log n), stable_sort는 추가 메모리가 충분할 때 O(n log n), 부족할 때 O(n log² n)이 될 수 있다. vector의 lower_bound는 O(log n)번 비교한다. 연결 리스트 같은 전방 반복자의 이동 횟수는 선형일 수 있으므로 비교 횟수와 총 실행 시간을 구분해야 한다.

## 4. 실무 검증과 적용 기준

- 키가 동일한 작업 세 개를 일부러 넣어 접수 순서가 유지되는지 검사한다.
- 빈 목록과 검색 실패를 테스트하고 end를 역참조하지 않는다.
- 정렬 후 우선순위를 바꿨다면 다시 정렬하거나 삽입 정책으로 불변식을 지킨다.
- 사용자 입력 문자열을 로케일별로 정렬할 때에는 원하는 collation 기준을 별도로 정한다.

매번 선형 탐색이 충분한 작은 목록을 복잡하게 만들 필요는 없다. 정렬을 한 번 하고 읽기 요청이 매우 많을 때 정렬 비용을 분산할 수 있다.

## 참고 자료

- [C++20 / Ranges](https://eel.is/c++draft/alg.sorting)
