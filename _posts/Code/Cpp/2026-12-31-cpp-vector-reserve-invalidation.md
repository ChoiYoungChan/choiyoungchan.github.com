---
title: "[C++] std::vector reserve와 resize의 차이, iterator 무효화 실수"
excerpt: "크기와 용량, 재할당, amortized complexity, 반복자 무효화 및 erase-remove 관용구를 C++ 예제로 설명합니다."
categories:
  - Cpp
tags:
  - C++
  - STL
  - Vector
  - Iterator
  - Memory
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /cpp/cpp-vector-reserve-invalidation/
---

## reserve를 했는데 왜 vector[0]에서 오류가 날까?

C++에서 `std::vector`는 연속 메모리에 요소를 저장하는 가변 길이 컨테이너다. 많은 요소에 대비해 메모리를 예약할 수 있지만, 용량을 확보하는 것과 실제 요소를 생성하는 것은 별개다.

```cpp
#include <cassert>
#include <vector>

int main() {
    std::vector<int> v;
    v.reserve(100);
    assert(v.size() == 0);
    assert(v.capacity() >= 100);

    // v[0] = 42; // 인덱스 0에 요소가 아직 없다.
    v.push_back(42);
    assert(v[0] == 42);

    v.resize(10);
    assert(v.size() == 10);
    assert(v[9] == 0);
}
```

reserve(n)은 적어도 n개까지 저장할 수 있는 용량을 확보하려는 요청이며 size를 변경하지 않는다. resize(n)은 실제 요소 개수를 n으로 변경하며 줄어드는 요소는 제거하고 새 요소가 필요하면 생성한다.

## 1. 반복자는 언제 무효화되는가?

```cpp
std::vector<int> nums{1, 2, 3};
const auto next = nums.capacity() + 1;
auto it = nums.begin();
nums.reserve(next);
// next가 이전 용량보다 크므로 재할당 후 it 사용 금지.
it = nums.begin();
assert(*it == 1);
```

저장소 재할당이 일어나면 기존 요소의 주소를 가리키던 포인터, 참조, 반복자가 무효화된다. 크기가 변하지 않았다고 주소가 유지되는 것은 아니다.

| 연산 | 무효화 조건 |
| --- | --- |
| reserve | 용량이 실제 변경되는 경우 모두 무효화 |
| push_back | 재할당 시 모두; 없으면 기존 end 무효화 |
| erase | 삭제 지점 및 이후 반복자·참조 무효화 |

## 2. 삭제하면서 반복하는 올바른 방법

```cpp
#include <vector>
#include <cassert>

int main() {
    std::vector<int> values{1, 2, 3, 4, 5, 6};
    for (auto it = values.begin(); it != values.end();) {
        if (*it % 2 == 0) {
            it = values.erase(it);
        } else {
            ++it;
        }
    }
    assert((values == std::vector<int>{1, 3, 5}));
}
```

erase는 삭제 후 다음 요소를 가리키는 반복자를 반환한다. 반복문에서 이전 반복자를 ++하면 무효화된 값을 사용하는 문제가 생길 수 있다. 다만 연속적으로 많은 항목을 지우면 매번 이후 요소를 이동하므로 최악 O(n²)이다.

C++20 이상에서는 `std::erase_if(values, [](int n){ return n % 2 == 0; });`를 사용할 수 있다. 이전 표준에서는 `std::remove_if`의 반환 위치부터 end까지 erase하는 방법이 일반적이다.

## 3. 복잡도와 reserve 전략

push_back은 평균적으로 상각 O(1)이다. 재할당 시에는 기존 요소를 이동 또는 복사해야 하므로 해당 호출 한 번의 비용은 O(n)이 될 수 있다. 구현마다 용량 증가율은 다르며 표준이 특정 증가율을 요구하지 않는다.

한 번에 추가할 개수가 알려져 있으면 reserve를 먼저 호출하는 것이 좋다. 그러나 반복문마다 reserve(size()+1)을 호출하면 구현의 일반적인 기하급수적 증가 전략을 방해하여 전체 비용이 증가할 수 있다.

## 4. 안전성 테스트

최대 크기를 고정하지 않고 10개부터 수십만 개까지 push하는 테스트를 구성하고, capacity가 바뀌는 지점을 기록한다. 포인터나 반복자를 장기 보관하는 코드가 있다면 재할당 직후 사용하는 경로가 없는지 검사한다. AddressSanitizer를 사용하면 해제된 이전 메모리를 읽는 일부 오류를 찾을 수 있으나 모든 iterator 오류를 검출하는 것은 아니다.



![vector 저장소 — size 2 — reserve → 새 메모리 — ID로 다시 찾아오기](/assets/images/editorial/cpp-vector-reserve-invalidation-deep-dive.svg)

*vector 저장소 개념도 (설명용).* 

## 5. 반복자가 아니라 인덱스를 저장할 때도 주의한다

재할당 직전 요소 위치를 인덱스로 기록하면 append 이후 같은 위치의 값을 다시 찾을 수 있다. 하지만 erase나 insert가 앞부분에서 일어나면 인덱스의 의미도 바뀐다. 다음 예제는 그 차이를 재현한다.

{% raw %}
~~~cpp
#include <cassert>
#include <vector>
#include <algorithm>
struct Item { int id; int price; };
int main() {
    std::vector<Item> items{{10,100},{20,200}};
    const auto index = 1u;
    items.reserve(items.capacity()+1);
    assert(items.at(index).id == 20);
    items.erase(items.begin());
    assert(items.size() == 1);
    const auto found = std::find_if(items.begin(),items.end(),
        [](const Item& p){ return p.id == 20; });
    assert(found != items.end() && found->price == 200);
    assert(index >= items.size());
}
~~~
{% endraw %}

이 예제에서 재할당 전의 주소는 사용할 수 없지만 append만 한 경우 인덱스는 유지된다. 삭제 뒤에는 기존 인덱스 1을 사용할 수 없어 제품 ID를 기준으로 다시 조회한다. 장기 참조가 필요하면 저장소의 수명과 안정적 식별자라는 두 문제를 따로 해결한다.

## 6. capacity 변화와 성능 실험

~~~cpp
#include <cassert>
#include <vector>
#include <iostream>
int main() {
    std::vector<int> values;
    unsigned changes = 0;
    for (int i=0; i<10000; ++i) {
        auto old = values.capacity();
        values.push_back(i);
        changes += old != values.capacity();
    }
    std::vector<int> reserved;
    reserved.reserve(10000);
    auto cap = reserved.capacity();
    for (int i=0; i<10000; ++i) reserved.push_back(i);
    assert(reserved.capacity()==cap && values==reserved);
    std::cout << changes << '\n';
}
~~~

첫 번째 벡터의 변경 횟수는 구현마다 다르다. 두 번째는 사전 예약 용량 안에서 append하므로 추가 재할당이 없다. reserve는 메모리를 실제 확보하므로 데이터 규모를 예측할 수 없는데 무조건 최대값을 요청하면 낭비할 수 있다. shrink_to_fit도 비구속적인 요청이며 호출 시 재할당이 발생할 수 있다.

## 참고 자료

- [C++ 표준 초안: vector capacity](https://eel.is/c++draft/vector.capacity)
- [C++ 표준 초안: vector modifiers](https://eel.is/c++draft/vector.modifiers)
