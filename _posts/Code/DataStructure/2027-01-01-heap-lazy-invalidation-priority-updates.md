---
title: "[자료구조] 우선순위가 바뀌는 작업 큐: 힙의 지연 무효화와 메모리 관리"
excerpt: "heapq와 버전 토큰을 활용해 우선순위 변경·취소·재등록을 처리하고, 오래된 항목을 정리하는 방법을 실습합니다."
categories:
  - "Data Structure"
tags:
  - "Python"
  - "Heap"
  - "Priority Queue"
  - "Data Structure"
toc: true
toc_sticky: true
date: 2027-01-01 14:03:55 +0900
last_modified_at: 2027-01-02
permalink: /data-structure/heap-lazy-invalidation-priority-updates/
---

## 왜 단순한 우선순위 큐는 작업 스케줄러에서 부족할까?

배치 작업 10만 건을 대기열에 넣고 나중에 고객 요청의 긴급도가 바뀐다고 하자. 매번 리스트 전체를 정렬하면 변경 한 번에 O(n log n)이 들고, 힙 내부 배열에서 특정 작업을 직접 찾아 수정하면 탐색 비용과 힙 불변식 복구 문제가 생긴다. 단순 삽입과 삭제만 필요한 힙과 임의 작업 갱신이 필요한 스케줄러는 요구가 다르다.

핵심은 기존 항목의 위치를 굳이 찾지 않는 것이다. 새 우선순위를 삽입하고, 이전 항목이 꺼내질 때 이미 유효하지 않다고 판정한다. 이를 지연 무효화(lazy invalidation)라고 한다.

## 1. 현재 상태와 힙의 역할을 분리

최소 힙의 루트에는 가장 작은 우선순위가 있다. 하지만 작업 ID가 A인 항목이 현재도 유효한지는 힙만으로 알 수 없다.

- live: 작업 ID → 현재 우선순위와 고유 토큰.
- heap: (우선순위, 토큰, 작업 ID)의 목록.
- 갱신: 새 토큰을 발급하고 live를 교체한 뒤 새 항목을 삽입한다.
- 취소: live에서 제거한다. 힙에 남은 항목은 더 이상 유효하지 않다.

토큰을 단조 증가시키면 동일 우선순위끼리 토큰 순으로 비교된다. 작업 객체끼리 직접 비교할 필요도 없다. 특히 취소했다가 동일한 ID와 우선순위로 재등록하는 경우에도 이전 항목이 다시 유효해지는 ABA 문제를 피할 수 있다.

## 2. 실행 예제: 갱신·취소·재등록

숫자가 작을수록 먼저 실행하는 큐를 구현한다. 외부 라이브러리 없이 Python 표준 라이브러리로 재현할 수 있다. 단일 스레드에서 쓰는 예제이며 동시 변경은 별도의 잠금이나 단일 소비자 구조로 보호해야 한다.

~~~python
import heapq
from itertools import count

class TaskQueue:
    def __init__(self):
        self.heap = []
        self.live = {}
        self.seq = count()

    def put(self, task, priority):
        token = next(self.seq)
        self.live[task] = (priority, token)
        heapq.heappush(self.heap, (priority, token, task))
        self._compact()

    def cancel(self, task):
        self.live.pop(task, None)
        self._compact()

    def pop(self):
        while self.heap:
            p, token, task = heapq.heappop(self.heap)
            if self.live.get(task) == (p, token):
                del self.live[task]
                self._compact()
                return task, p
        raise IndexError("empty queue")

    def _compact(self):
        if len(self.heap) > 2 * len(self.live) + 64:
            self.heap = [(p, t, k)
                         for k, (p, t) in self.live.items()]
            heapq.heapify(self.heap)

q = TaskQueue()
q.put("A", 1)
q.put("B", 3)
q.put("A", 5)  # supersedes A at priority 1
q.put("C", 2)
q.cancel("C")
assert q.pop() == ("B", 3)
assert q.pop() == ("A", 5)
q.put("X", 5)
q.cancel("X")
q.put("X", 5)
assert q.pop() == ("X", 5)
try:
    q.pop()
except IndexError:
    print("B -> A; recreated X; empty")
else:
    raise AssertionError("stale entry returned")
~~~

예상 출력: B -> A; recreated X; empty. A는 처음 우선순위 1이지만 5로 바뀌었다. C는 우선순위 2로 들어왔지만 취소했다. 따라서 힙 내부에서 이전 A와 C가 먼저 나와도 실제 작업으로 반환되지 않는다.

## 3. 시간 복잡도는 현재 작업 수만으로 결정되지 않는다

N을 유효 작업 수, H를 힙에 남아 있는 물리 항목 수라고 하자. 갱신의 기본 비용은 O(log H), live 조회는 평균 O(1)이다. 유효 항목을 하나 반환하기 전에 낡은 항목 k개를 버린다면 해당 pop은 O((k+1) log H)까지 증가할 수 있다.

각 오래된 항목은 결국 한 번만 제거된다. 따라서 장기간의 처리량은 양호할 수 있지만, 개별 pop 지연이 짧다는 보장은 없다. 같은 작업을 수십만 번 갱신하고 pop을 하지 않으면 메모리 역시 H에 비례해서 늘어난다.

예제는 H > 2N + 64일 때 live만으로 힙을 다시 구성한다. heapify는 선형 시간이다. 갱신/취소로 충분한 낡은 항목이 쌓였을 때만 재구성하므로 매번 전체 배열을 훑는 방식보다 비용을 분산할 수 있다. 64는 예제의 여유분이지 모든 서비스에 적합한 최적값은 아니다.

## 4. 대안 비교

| 방식 | 장점 | 단점 |
| --- | --- | --- |
| 매번 정렬 | 구현과 점검이 쉽다 | 잦은 삽입·갱신에 비효율적 |
| 지연 무효화 힙 | 표준 라이브러리만으로 구현 | 낡은 항목·순간 지연 관리 필요 |
| 인덱스 힙 | ID별 위치를 추적해 O(log N) 갱신 | 위치 맵 유지와 구현 복잡도 증가 |
| DB 기반 큐 | 프로세스 종료 후에도 작업 보존 가능 | 네트워크·트랜잭션 비용 |

실시간 마감이 매우 엄격하다면 지연 무효화의 최악 지연을 고려해야 한다. 변경 빈도가 낮고 작업 수도 적다면 단순 정렬 목록이 더 적절할 수도 있다. 영속성과 여러 워커가 중요하다면 위의 메모리 큐만으로는 장애 복구를 보장하지 못한다.

## 5. 성능을 검증하는 실험

같은 난수 시드로 10만 개의 삽입·갱신·취소 시퀀스를 생성한다. live의 최솟값을 순차 검색하는 참조 모델과 매 pop 결과를 대조한다. 동률일 때는 토큰 순서도 확인한다. 갱신 비율을 10%, 50%, 90%로 바꿔 전체 처리 시간, pop p95/p99, 최대 H/N 비율과 메모리를 각각 기록한다.

반복 갱신 후 한꺼번에 pop하는 시나리오, 모두 취소한 후 비어 있는 큐, 동일 ID 재등록, 동률을 집중 테스트한다. 단순 평균 지연만 비교하면 재구성 시점의 일시적인 지연을 놓친다. 운영에서는 큐 길이뿐 아니라 유효 항목 수 및 재구성 횟수를 따로 관찰한다.



## 6. 실제 10,000회 무작위 연산 검증

위 TaskQueue 클래스를 그대로 사용한다. 단순 사전으로 기준 모델을 만들고, 우선순위와 삽입 순번을 기준으로 비교한다. 힙의 stale 항목 수 상한도 매번 확인한다.

![힙과 참조 모델을 비교하는 속성 시험](/assets/images/editorial/datastructure-heap-lazy-invalidation-priority-updates-deep-dive.svg)

*put/cancel/pop 난수 → live 기준 정답 → 힙 결과·상한 검증*

~~~python
import random
rng=random.Random(42)
q=TaskQueue()
ref={}
sequence=0
pops=0
for _ in range(10000):
    op=rng.randrange(3)
    key=rng.randrange(50)
    if op==0:
        p=rng.randrange(10)
        q.put(key,p); ref[key]=(p,sequence); sequence+=1
    elif op==1:
        q.cancel(key); ref.pop(key,None)
    elif ref:
        k=min(ref,key=ref.get)
        p,_=ref.pop(k)
        assert q.pop()==(k,p)
        pops+=1
    else:
        try: q.pop()
        except IndexError: pass
        else: raise AssertionError("nonempty")
    assert len(q.heap)<=2*len(q.live)+64
print("validated pops",pops)
~~~

실험에서는 2,844회 유효 pop이 기준 모델과 완전히 일치했다. 동일 순번을 직접 추적하기 때문에 우선순위가 같은 작업의 FIFO 순서와 취소 후 재등록이 모두 검증된다. 입력의 priority는 정렬 가능한 일관된 타입으로 제한해야 한다. NaN처럼 비교 순서가 불완전한 값과 이종 타입을 허용하면 힙 불변식 또는 live 상태가 깨질 수 있다. 대규모 운영에서는 재구성 전후의 최대 메모리와 지연을 측정하고, 중단 복구가 필요할 때는 DB의 원본 작업 상태를 별도로 유지한다.

## 참고 자료

- [Python heapq documentation](https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes)