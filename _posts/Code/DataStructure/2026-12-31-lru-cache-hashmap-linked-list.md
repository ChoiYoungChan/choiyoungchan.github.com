---
title: "[Data Structure] LRU Cache 설계: 해시맵과 이중 연결 리스트의 결합"
excerpt: "최근 사용하지 않은 항목을 O(1)에 제거하는 LRU 캐시를 구현하고 캐시 히트, 동시성 및 TTL 차이를 정리합니다."
categories:
  - Data Structure
tags:
  - Data Structure
  - LRU Cache
  - Hash Map
  - Linked List
  - Python
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /data-structure/lru-cache-hashmap-linked-list/
---

## 어떤 항목을 제거할 것인가?

데이터 조회 결과를 메모리에 캐싱하면 동일 요청의 처리 시간을 절약할 수 있다. 하지만 무제한 보관할 수는 없다. LRU(Least Recently Used)는 마지막 접근 시각이 가장 오래된 항목을 제거하는 정책이다. 최근 참조한 데이터가 다시 참조될 가능성이 높다는 지역성 가정에 잘 맞는 워크로드에서 유용하다.

정렬된 배열로 마지막 접근 순서를 유지하면 항목을 찾거나 이동할 때 많은 비용이 든다. 해시맵으로 노드를 바로 찾고 이중 연결 리스트로 접근 순서를 유지하면 평균 O(1) 연산이 가능하다.

## 1. 불변식

- 맵의 key마다 리스트에 노드가 정확히 하나 있다.
- 리스트의 왼쪽은 오래된 항목, 오른쪽은 최근 항목이다.
- get 성공과 put 갱신 시 해당 항목을 오른쪽으로 이동한다.
- 용량을 초과하면 왼쪽 항목을 제거한다.

Python의 collections.OrderedDict가 이러한 순서 조작을 제공하므로 구조의 의미를 직접 확인하기 좋은 예제가 된다.

```python
from collections import OrderedDict

class LRU:
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("positive capacity required")
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            raise KeyError(key)
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)

cache = LRU(2)
cache.put("a", 1)
cache.put("b", 2)
assert cache.get("a") == 1
cache.put("c", 3)
assert list(cache.data) == ["a", "c"]
assert "b" not in cache.data

cache.put("a", 10)
assert list(cache.data) == ["c", "a"]
assert cache.get("a") == 10
```

직접 구현한다면 각 노드에 prev, next 포인터를 두고 해시맵에서 해당 노드를 찾아 연결을 해제한 뒤 꼬리에 삽입한다. 양 끝에 sentinel 노드를 두면 비어 있는 리스트와 첫·마지막 삽입 및 삭제의 조건 분기를 줄일 수 있다.

## 2. 시간과 공간 복잡도

해시맵 찾기 및 순서 위치 변경이 평균 O(1)이므로 get/put도 평균 O(1)이다. 해시 충돌 등의 최악 조건을 포함하면 모든 입력에서 엄밀한 상수 시간을 보장한다고 말할 수는 없다. 노드 저장 공간은 O(capacity)이며 본문 값의 크기는 별도 고려한다.

용량을 항목 개수로 제한할지 메모리 바이트 수로 제한할지는 중요하다. 크기가 수 KB인 항목과 수백 MB인 항목을 동일하게 셀 경우 실제 메모리 한도를 제어하지 못한다.

## 3. LRU가 잘 맞지 않는 경우

용량이 100이고 사용자가 101개의 서로 다른 key를 항상 순서대로 반복 조회한다고 가정하자. 매번 필요한 항목은 바로 이전에 제거되므로 히트율이 낮아진다. 한 번만 접근하는 대형 데이터도 자주 쓰는 데이터를 밀어낼 수 있다. 워크로드에 따라 LFU나 admission policy를 함께 고려해야 한다.

TTL(Time To Live)은 일정 시간이 지나면 값이 만료되는 별도 정책이다. LRU에서 오래된 값이 계속 접근될 경우 만료되지 않을 수 있다. 최신성이 중요한 데이터에는 TTL 또는 변경 시 무효화 조건이 필요하다.

## 4. 테스트 및 운영 고려 사항

용량 1, 동일 key 갱신, 존재하지 않는 key 조회, None 값 보관 등 경계 조건을 검증한다. 조회 실패를 None과 같은 일반 값으로 반환하면 캐시된 None과 구분하기 어려우므로 예외 또는 전용 sentinel을 선택한다.

다중 스레드에서 get과 put은 순서도 수정하므로 단순 읽기처럼 취급할 수 없다. 잠금으로 복합 동작을 보호하거나 검증된 동시성 지원 캐시를 선택한다. 여러 요청이 같은 누락 key를 동시에 조회하는 cache stampede도 별도의 동시 호출 합치기 전략이 필요하다.


## 접근 로그로 용량과 히트율 결정하기

![접근 로그로 용량과 히트율 결정하기](/assets/images/editorial/datastructure-lru-cache-hashmap-linked-list-deep-dive.svg)

같은 캐시 구현에서도 접근 패턴에 따라 히트율은 크게 달라집니다. 5개의 키를 반복 순회하는 스캔과 3개의 핫키가 반복되는 경우를 비교합니다.

~~~python
from collections import OrderedDict
class Cache:
    def __init__(self,k): self.k=k; self.d=OrderedDict()
    def access(self,key):
        hit=key in self.d
        self.d[key]=None
        self.d.move_to_end(key)
        if len(self.d)>self.k: self.d.popitem(last=False)
        return hit
def hit_rate(trace,k):
    c=Cache(k)
    return sum(c.access(x) for x in trace)/len(trace)
scan=list(range(5))*20
hot=[0,1,0,1,2]*20
assert hit_rate(scan,4)==0
assert hit_rate(scan,5)==.95
assert hit_rate(hot,3)==.97
print([hit_rate(scan,k) for k in (4,5)],hit_rate(hot,3))
~~~

용량 4의 스캔은 0%, 용량 5는 첫 5번만 miss라서 95%, 핫키 용량 3은 97%입니다. 실제 trace를 시간순으로 재생하여 miss 비용을 평가합니다. 평균 조회 비용은 hit_rate × hit_latency + (1-hit_rate) × miss_latency로 근사할 수 있으나 tail latency를 따로 봐야 합니다. 연결 리스트 노드에 hash map key를 유지하면 eviction 시 해당 map entry도 O(1)에 제거합니다. TTL은 조회 시각과 별개로 만료 시각을 함께 검사하며, 큰 캐시에서는 만료된 항목을 능동적으로 제거할지 정책이 필요합니다. 동시 접근 시 get도 순서를 수정하므로 단일 lock으로 일관성을 지키되 loader I/O 동안 lock을 유지하지 않도록 single-flight를 별도 구성합니다.

## 참고 자료

- [Python collections.OrderedDict](https://docs.python.org/3/library/collections.html#collections.OrderedDict)
- [Python functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache)

[Top](#){: .btn .btn--primary }{: .align-right}
