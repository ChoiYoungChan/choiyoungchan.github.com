---
title: "[Data Structure] Monotonic Queue: 슬라이딩 윈도우 최댓값을 O(n)에 구하는 방법"
excerpt: "단조 감소 덱의 인덱스 불변식, 만료 제거 및 각 항목의 상각 비용을 Python으로 설명합니다."
categories:
  - Data Structure
tags:
  - Data Structure
  - Monotonic Queue
  - Deque
  - Sliding Window
  - Python
toc: true
toc_sticky: true
date: 2027-01-01 01:18:50 +0900
last_modified_at: 2027-01-02
permalink: /data-structure/monotonic-queue-sliding-window-maximum/
---

## 모든 구간의 최댓값을 반복해서 다시 계산하지 않으려면?

길이 k의 창을 배열 위에서 한 칸씩 이동하면서 매 구간의 최댓값을 구한다고 하자. 각 구간마다 max를 실행하면 O(nk)가 필요하다. 매 이동에서 새로 들어온 원소와 나가는 원소만 고려하도록 자료구조를 유지하면 O(n)으로 계산할 수 있다.

필요한 구조는 후보 인덱스가 증가하는 순서로 저장되고, 대응하는 값은 감소하는 순서로 유지되는 deque이다.

## 1. Python 구현

```python
from collections import deque

def sliding_max(a, k):
    if not 1 <= k <= len(a):
        raise ValueError("invalid window size")
    candidates = deque()
    result = []

    for i, value in enumerate(a):
        while candidates and candidates[0] <= i - k:
            candidates.popleft()

        while candidates and a[candidates[-1]] <= value:
            candidates.pop()

        candidates.append(i)

        if i >= k - 1:
            result.append(a[candidates[0]])

    return result

assert sliding_max([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3,3,5,5,6,7]
assert sliding_max([2, 2, 2], 2) == [2,2]
assert sliding_max([4, 1, 0], 1) == [4,1,0]
```

## 2. 작은 후보를 제거해도 되는 이유

새 값 v가 이전 후보 u보다 같거나 크고 더 늦게 들어왔다면, 두 값이 함께 창에 있는 동안 u는 최댓값이 될 필요가 없다. 또한 u는 v보다 먼저 창에서 만료된다. 따라서 u를 후보에서 영구 제거해도 향후 구간의 최댓값을 잃지 않는다.

같은 값을 가진 항목도 인덱스를 저장해야 만료 여부를 정확히 파악할 수 있다. 위 코드에서는 더 최근의 같은 값만 남긴다.

## 3. 상각 복잡도

각 인덱스는 덱에 한 번 삽입된다. 이후 앞 또는 뒤에서 최대 한 번 제거된다. 특정 단계에서 많은 후보를 pop하더라도 전체 pop 횟수는 n을 넘지 않는다. 따라서 총 시간 O(n), 덱의 보조 공간 O(k), 반환 결과 공간 O(n-k+1)이다.

## 4. 검증과 응용

```python
import random
rng = random.Random(42)
for _ in range(1000):
    a = [rng.randrange(-20, 21) for _ in range(rng.randrange(1, 50))]
    k = rng.randrange(1, len(a) + 1)
    expected = [max(a[i:i+k]) for i in range(len(a)-k+1)]
    assert sliding_max(a, k) == expected
```

최댓값 외에 최솟값은 비교 방향을 바꾸어 구현할 수 있다. 실시간 센서의 최근 k개 측정값 최대/최소를 추적할 수 있지만 시간 기반 창은 고정 개수 창과 다르므로 timestamp 기준 만료 정책을 구성해야 한다. 중앙값이나 임의 순위 통계에는 단조 큐만으로 충분하지 않다.

## 5. 인덱스별 덱 상태를 따라가 보기

![길이 3의 창에서 오래된 후보와 작은 후보를 제거하는 과정](/assets/images/editorial/monotonic-window-trace.svg)

입력 [4, 2, 2, 6, 1]의 길이 3 창을 예로 들면 다음과 같습니다. 덱의 원소는 값이 아니라 인덱스입니다.

| i | 입력 값 | 후보 인덱스 | 완성된 창 최댓값 |
|---|---:|---|---:|
| 0 | 4 | [0] | - |
| 1 | 2 | [0,1] | - |
| 2 | 2 | [0,2] | 4 |
| 3 | 6 | [3] | 6 |
| 4 | 1 | [3,4] | 6 |

i=3에서 인덱스 0은 만료되고 인덱스 2는 더 큰 6에 밀려 사라집니다. 매 순간 덱의 인덱스가 증가하고 값은 엄격히 감소함을 확인할 수 있습니다.

## 6. 최솟값과 최댓값으로 최근 변동 폭 구하기

~~~python
from collections import deque

def sliding_span(a, k):
    if not 1 <= k <= len(a):
        raise ValueError("invalid window")
    hi, lo, out = deque(), deque(), []
    for i, x in enumerate(a):
        while hi and hi[0] <= i-k: hi.popleft()
        while lo and lo[0] <= i-k: lo.popleft()
        while hi and a[hi[-1]] <= x: hi.pop()
        while lo and a[lo[-1]] >= x: lo.pop()
        hi.append(i)
        lo.append(i)
        if i >= k-1:
            out.append(a[hi[0]] - a[lo[0]])
    return out

assert sliding_span([4,2,2,6,1], 3) == [2,4,5]
~~~

센서 노이즈, 최근 가격 변동 폭 등에서 사용할 수 있습니다. 최댓값 및 최솟값의 두 덱은 각각 O(k)만 저장하므로 전체 복잡도는 여전히 O(n) 시간과 O(k) 보조 공간입니다. 입력값의 순서가 일관된 비교를 지원해야 하며 NaN처럼 비교가 부분적으로만 정의되는 값을 사전에 처리해야 합니다.

## 참고 자료

- [Python collections.deque](https://docs.python.org/3/library/collections.html#collections.deque)
- [Lemire, Streaming Maximum-Minimum Filter Using No More than Three Comparisons per Element (2006)](https://arxiv.org/abs/cs/0610046)

[Top](#){: .btn .btn--primary }{: .align-right}
