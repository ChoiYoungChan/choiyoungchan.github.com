---
title: "[Python] 파이썬 딕셔너리(Dictionary)와 Bool 완벽 가이드: 초보자도 쉽게 이해하는 핵심 개념 총정리"
excerpt: Dictionary, Bool

categories:
  - python
tags:
  - [Python, Dictionary, Bool, 딕셔너리]

toc: true
toc_sticky: true
 
date: 2024-09-07
last_modified_at: 2027-01-02
---

# 파이썬 딕셔너리(Dictionary)와 Bool 완벽 가이드: 초보자도 쉽게 이해하는 핵심 개념 총정리

파이썬은 강력하고 유연한 프로그래밍 언어로, 다양한 자료형을 제공합니다. 그중에서도 딕셔너리(Dictionary)와 Bool은 핵심적인 역할을 수행하며, 파이썬 프로그래밍의 기초를 다지는 데 필수적입니다. 이 글에서는 딕셔너리와 Bool의 개념부터 활용법, 주의사항까지 초보자도 쉽게 이해할 수 있도록 자세히 설명합니다.

## 1. 딕셔너리(Dictionary): 키-값 쌍의 강력한 자료구조

### 1.1 딕셔너리란 무엇인가?

딕셔너리는 키(Key)와 값(Value)의 쌍으로 이루어진 자료구조입니다. 마치 사전처럼 특정 키를 통해 연결된 값을 빠르게 찾을 수 있습니다. 딕셔너리는 Python 3.7부터 삽입 순서를 보장하며, 키를 통해 값에 직접 접근할 수 있어 효율적인 데이터 관리가 가능합니다.

### 1.2 딕셔너리 생성 및 기본 사용법

```python
# 딕셔너리 생성
my_dict = {"name": "John", "age": 30, "city": "New York"}

# 값 접근
print(my_dict["name"])  # 출력: John

# 값 수정
my_dict["age"] = 31

# 새로운 키-값 쌍 추가
my_dict["job"] = "Engineer"

# 값 삭제
del my_dict["city"]

# 딕셔너리 전체 출력
print(my_dict)  # 출력: {'name': 'John', 'age': 31, 'job': 'Engineer'}
```

### 1.3 딕셔너리 관련 유용한 메서드

* `keys()`: 딕셔너리의 모든 키를 반환합니다.
* `values()`: 딕셔너리의 모든 값을 반환합니다.
* `items()`: 딕셔너리의 모든 키-값 쌍을 튜플 형태로 반환합니다.
* `get(key, default)`: 키에 해당하는 값을 반환하고, 키가 없으면 `default` 값을 반환합니다.
* `update(other_dict)`: 다른 딕셔너리의 키-값 쌍을 현재 딕셔너리에 추가하거나 업데이트합니다.

```python
my_dict = {"name": "John", "age": 30}

print(my_dict.keys())  # 출력: dict_keys(['name', 'age'])
print(my_dict.values())  # 출력: dict_values(['John', 30])
print(my_dict.items())  # 출력: dict_items([('name', 'John'), ('age', 30)])

print(my_dict.get("city", "Unknown"))  # 출력: Unknown

my_dict.update({"city": "New York", "job": "Engineer"})
print(my_dict)  # 출력: {'name': 'John', 'age': 30, 'city': 'New York', 'job': 'Engineer'}
```

### 1.4 딕셔너리 활용 예시

딕셔너리는 다양한 상황에서 유용하게 활용될 수 있습니다.

* **설정 파일 관리**: 프로그램 설정을 키-값 쌍으로 저장하여 관리할 수 있습니다.
* **데이터베이스 레코드 표현**: 데이터베이스 레코드를 딕셔너리로 표현하여 데이터를 효율적으로 처리할 수 있습니다.
* **JSON 데이터 처리**: JSON 데이터를 파이썬 딕셔너리로 변환하여 데이터를 쉽게 조작할 수 있습니다.

```python
# 설정 파일 관리 예시
config = {"host": "localhost", "port": 8080, "debug": True}

# 데이터베이스 레코드 표현 예시
user = {"id": 123, "name": "Alice", "email": "alice@example.com"}

# JSON 데이터 처리 예시
import json

json_data = '{"name": "Bob", "age": 25}'
data = json.loads(json_data)
print(data["name"])  # 출력: Bob
```

### 1.5 딕셔너리 사용 시 주의사항

* 키는 해시 가능한 객체여야 합니다. 튜플도 원소가 모두 해시 가능해야 합니다.
* 키는 중복될 수 없습니다.
* 삽입 순서와 정렬 순서는 별개이므로 정렬 필요 시 명시적으로 정렬합니다.

## 2. Bool: 참과 거짓을 표현하는 논리 자료형

### 2.1 Bool 자료형이란 무엇인가?

Bool은 참(True) 또는 거짓(False)을 표현하는 논리 자료형입니다. 조건문, 반복문 등 프로그램의 흐름을 제어하는 데 필수적인 역할을 수행합니다.

### 2.2 Bool 값 생성 및 기본 사용법

```python
# Bool 값 생성
is_true = True
is_false = False

# 비교 연산
x = 10
y = 5
print(x > y)  # 출력: True
print(x == y)  # 출력: False

# 논리 연산
print(is_true and is_false)  # 출력: False
print(is_true or is_false)  # 출력: True
print(not is_true)  # 출력: False
```

### 2.3 Bool 값으로 평가되는 다양한 상황

파이썬에서는 다양한 값이 Bool 값으로 평가됩니다.

* **False로 평가되는 값**: `False`, `None`, `0`, `0.0`, `''`, `[]`, `{}`, `()` 등
* **True로 평가되는 값**: 일반적으로 0이 아닌 수와 비어 있지 않은 컨테이너; 사용자 정의 객체는 __bool__ 또는 __len__에 따라 다릅니다.

```python
print(bool(0))  # 출력: False
print(bool("Hello"))  # 출력: True
print(bool([]))  # 출력: False
print(bool([1, 2, 3]))  # 출력: True
```

### 2.4 Bool 활용 예시

Bool은 조건문, 반복문, 함수 등 다양한 상황에서 활용됩니다.

* **조건문**: 특정 조건이 참인지 거짓인지에 따라 다른 코드를 실행합니다.
* **반복문**: 특정 조건이 참인 동안 코드를 반복 실행합니다.
* **함수**: 함수의 반환 값을 Bool 값으로 설정하여 성공 여부를 나타낼 수 있습니다.

```python
# 조건문 예시
age = 20
if age >= 19:
    print("성인입니다.")
else:
    print("미성년자입니다.")

# 반복문 예시
count = 0
while count < 5:
    print(count)
    count += 1

# 함수 예시
def is_even(number):
    return number % 2 == 0

print(is_even(4))  # 출력: True
print(is_even(7))  # 출력: False
```

### 2.5 Bool 사용 시 주의사항

* Bool 값은 대소문자를 구분하므로, `True`와 `False`를 정확하게 사용해야 합니다.
* Bool 값을 비교할 때는 `==` 연산자를 사용하고, `is` 연산자는 객체의 동일성을 비교하므로 주의해야 합니다.

## 3. 결론

파이썬 딕셔너리와 Bool은 파이썬 프로그래밍의 핵심적인 요소입니다. 딕셔너리는 효율적인 데이터 관리를 가능하게 하고, Bool은 프로그램의 흐름을 제어하는 데 필수적인 역할을 수행합니다.
<br><br>

## 실무 예제: 설정값 0을 기본값으로 덮어쓰지 않기

dict.get과 or를 섞으면 값이 실제로 존재해도 False로 평가되는 정상 값이 덮어써질 수 있다. 0초 지연과 미설정 상태를 구분하는 설정 파서는 별도의 sentinel 객체로 누락을 표시한다.

![누락, 0, False는 서로 다르다](/assets/images/editorial/python-dictionary-bool-deep-dive.svg)

*키 존재 여부 → 값의 truthiness → 업무 규칙*

~~~python
missing=object()
def delay(config):
    value=config.get("delay",missing)
    if value is missing:
        return 30
    if type(value) is not int or value<0:
        raise ValueError("invalid delay")
    return value
assert delay({})==30 and delay({"delay":0})==0
for v in (False,None,-1):
    try: delay({"delay":v})
    except ValueError: pass
    else: raise AssertionError(v)
d={True:"bool",1:"integer",1.0:"float"}
assert len(d)==1
print(delay({}),delay({"delay":0}),d)
~~~

출력 30 0 {True: 'float'}. bool은 int의 하위 타입이며 1, 1.0, True가 같은 해시와 동등성을 가지므로 dict의 같은 키로 취급된다. 키는 단순히 불변이 아니라 해시 가능해야 한다. 튜플 내부에 리스트가 있으면 해시할 수 없다. Python 3.7부터 삽입 순서는 보장되지만 정렬 순서는 아니다. and/or는 항상 bool을 반환하지 않고 선택된 피연산자를 반환한다. [Python 표준 타입](https://docs.python.org/3/library/stdtypes.html).


[Top](#){: .btn .btn--primary }{: .align-right}
