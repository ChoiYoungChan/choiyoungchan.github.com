---
title: "[Python] 파이썬 검색(Searching) 완벽 가이드: 데이터 탐색의 모든 것, 초보자도 쉽게 이해하는 방법"
excerpt: Searching

categories:
  - python
tags:
  - [Python, Searching, 검색, 파이썬]

toc: true
toc_sticky: true
 
date: 2024-09-07
last_modified_at: 2027-01-02 04:10:00 +0900
---

# 파이썬 검색(Searching) 완벽 가이드: 데이터 탐색의 모든 것, 초보자도 쉽게 이해하는 방법

파이썬 검색(Searching)은 데이터 집합에서 특정 값을 찾는 과정으로, 데이터 처리 및 분석에서 필수적인 기술입니다. 파이썬은 다양한 검색 알고리즘과 내장 함수를 제공하여 효율적인 데이터 검색을 지원합니다. 이 글에서는 파이썬 검색의 기본 개념, 다양한 검색 알고리즘, 내장 함수, 사용자 정의 검색 등을 예제 코드와 함께 자세히 설명합니다.

## 1. 검색(Searching)이란 무엇인가?

검색은 데이터 집합에서 특정 값을 찾는 과정입니다. 검색 알고리즘은 데이터 집합의 크기, 데이터의 정렬 여부, 검색 방식 등에 따라 다양한 종류가 있습니다. 효율적인 검색 알고리즘을 선택하는 것은 데이터 처리 성능에 큰 영향을 미칩니다.

## 2. 파이썬 내장 검색 함수

### 2.1. `in` 연산자

`in` 연산자는 시퀀스(리스트, 튜플, 문자열 등)에 특정 값이 존재하는지 확인합니다. 존재하면 `True`, 존재하지 않으면 `False`를 반환합니다.

```python
numbers = [1, 2, 3, 4, 5]
print(3 in numbers)  # 출력: True
print(6 in numbers)  # 출력: False

text = "Hello, World!"
print("World" in text)  # 출력: True
```

### 2.2. `index()` 메서드

`index()` 메서드는 시퀀스에서 특정 값의 첫 번째 인덱스를 반환합니다. 값이 존재하지 않으면 `ValueError` 예외가 발생합니다.

```python
numbers = [1, 2, 3, 4, 5]
print(numbers.index(3))  # 출력: 2

# numbers.index(6)  # ValueError 발생
```

### 2.3. `find()` 메서드

`find()` 메서드는 문자열에서 특정 부분 문자열의 첫 번째 인덱스를 반환합니다. 부분 문자열이 존재하지 않으면 `-1`을 반환합니다.

```python
text = "Hello, World!"
print(text.find("World"))  # 출력: 7
print(text.find("Python"))  # 출력: -1
```

## 3. 다양한 검색 알고리즘

### 3.1. 순차 검색(Sequential Search)

데이터 집합의 처음부터 순차적으로 탐색하며 값을 찾는 알고리즘입니다. 구현이 간단하지만, 데이터 집합이 클 경우 성능이 저하될 수 있습니다.

```python
def sequential_search(arr, target):
    for i in range(len(arr)):
        if arr[i] == target:
            return i
    return -1
```

### 3.2. 이진 검색(Binary Search)

정렬된 데이터 집합에서 중간값을 기준으로 탐색 범위를 반으로 줄여가며 값을 찾는 알고리즘입니다. 순차 검색보다 훨씬 빠른 성능을 보이지만, 정렬된 데이터에서만 사용할 수 있습니다.

```python
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1
```

### 3.3. 해시 테이블(Hash Table)

키-값 쌍을 저장하는 자료구조로, 해시 함수를 사용하여 특정 값의 존재 여부를 빠르게 확인할 수 있습니다. 파이썬의 `dict` 자료형이 해시 테이블을 기반으로 구현되어 있습니다.

```python
my_dict = {"apple": 1, "banana": 2, "cherry": 3}
print("apple" in my_dict)  # 출력: True
print(my_dict.get("banana"))  # 출력: 2
```

## 4. 사용자 정의 검색

사용자 정의 검색 함수를 만들어 특정 조건에 맞는 값을 찾을 수 있습니다.

```python
def find_even_numbers(arr):
    even_numbers = []
    for num in arr:
        if num % 2 == 0:
            even_numbers.append(num)
    return even_numbers

numbers = [1, 2, 3, 4, 5, 6]
even_numbers = find_even_numbers(numbers)
print(even_numbers)  # 출력: [2, 4, 6]
```

## 5. 결론

파이썬 검색은 데이터를 효율적으로 탐색하고 활용하는 데 필수적인 기술입니다. 내장 함수와 다양한 검색 알고리즘을 익히고, 필요에 따라 적절한 방법을 선택하여 사용하면 더욱 효율적인 파이썬 코드를 작성할 수 있습니다.
<br><br>

![탐색 요구사항과 전처리 비용에 맞는 자료구조를 선택한다.](/assets/images/editorial/python-searching-deep-dive.svg)

*탐색 요구사항과 전처리 비용에 맞는 자료구조를 선택한다.*

## 6. 중복값과 범위 검색

이진 검색은 같은 값이 여러 번 나올 때 첫 위치를 보장하지 않는다. 정렬된 배열에서 bisect_left와 bisect_right를 사용하면 같은 값의 전체 범위와 삽입 위치를 얻는다.

~~~python
from bisect import bisect_left,bisect_right
a=[1,2,2,2,4,9]
l,r=bisect_left(a,2),bisect_right(a,2)
assert (l,r)==(1,4)
assert a[l:r]==[2,2,2]
assert bisect_left(a,3)==4
import random
rng=random.Random(27)
for _ in range(1000):
    a=sorted(rng.choices(range(100),k=50))
    target=rng.randrange(101)
    loc=binary_search(a,target)
    assert (loc!=-1)==(target in a)
    if loc!=-1: assert a[loc]==target
~~~

| 방식 | 전처리 | 조회 | 주의점 |
|---|---|---|---|
| list 선형 | 없음 | O(n) | 조회 적을 때 단순 |
| 이진 검색 | 정렬 O(n log n) | O(log n) | 삽입은 리스트 이동 O(n) |
| set/dict | 평균 O(n) | 평균 O(1) | 순위·범위 검색에는 부적합 |

예를 들어 로그 100만 건에서 키 존재 여부를 1만 번 묻는다면 set을 만드는 초기 시간과 추가 메모리를 감수할 가치가 있다. 반대로 정렬 순서와 구간 검색이 필요하면 bisect가 적합할 수 있다. dict.get(key)가 None인 경우 저장된 값 None과 키의 부재가 혼동될 수 있으므로 key in d 또는 별도 sentinel을 사용한다.

- [Python bisect](https://docs.python.org/3/library/bisect.html)


[Top](#){: .btn .btn--primary }{: .align-right}
