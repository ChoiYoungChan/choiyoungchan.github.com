---
title: "[Python] dataclass frozen·slots·default_factory: 값 객체 설계와 가변 기본값 문제"
excerpt: "dataclass의 자동 생성 메서드, 불변 객체, 리스트의 기본값 공유 방지와 해시 계약을 실습합니다."
categories:
  - python
tags:
  - Python
  - dataclasses
  - Value Object
  - Hash
  - Type Hints
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /python/python-dataclass-frozen-slots/
---

## 데이터만 보관하는 클래스의 반복 코드 줄이기

API 응답을 내부 모델로 변환할 때 객체의 필드를 정의하고 생성자, 비교 및 디버깅 출력을 매번 작성할 필요는 없다. Python의 dataclass는 선언된 필드로부터 일부 메서드를 자동 생성한다. 다만 타입 힌트가 런타임 입력값 검증을 자동 수행하는 것은 아니다.

## 1. default_factory로 가변 기본값 분리

```python
from dataclasses import dataclass, field

@dataclass
class Job:
    id: str
    labels: list[str] = field(default_factory=list)

a = Job("first")
b = Job("second")
a.labels.append("urgent")
assert b.labels == []
```

default_factory는 인스턴스를 생성할 때 함수를 호출해 별도의 리스트를 만든다. 동일한 리스트 객체를 여러 인스턴스가 기본값으로 공유하는 실수를 피할 수 있다. 기본값 생성 비용이 필요한 시점에 발생한다는 점도 중요하다.

## 2. 식별자를 값 객체로 표현

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class ProductKey:
    seller_id: str
    sku: str

    def __post_init__(self):
        if not self.seller_id or not self.sku:
            raise ValueError("seller_id and sku required")

p = ProductKey("seller-001", "SKU-A")
q = ProductKey("seller-001", "SKU-A")
assert p == q
assert len({p, q}) == 1
```

frozen=True는 속성 할당을 금지하는 동작을 생성하며 기본적인 값 객체 설계에 적합하다. slots=True는 일반적인 경우 인스턴스별 __dict__를 만들지 않아 구조를 명확히 하고 메모리 사용량을 줄일 수 있다(Python 3.10 이상). 상속 등으로 인해 __dict__가 유지되는 경우도 있다.

## 3. frozen은 깊은 불변성을 보장하지 않는다

```python
@dataclass(frozen=True)
class Config:
    tags: list[str]

c = Config(["default"])
c.tags.append("new")  # 내부 리스트는 여전히 가변
```

변경 불가능한 값으로 표현하려면 tuple[str, ...] 같은 불변 컨테이너를 사용하고 내부 원소도 불변인지 확인한다. 위 Config는 frozen이어도 리스트 자체가 해시 불가능하므로 hash(c)를 호출할 수 없다. 해시값이 사용 도중 달라지는 객체를 dict key나 set 원소로 사용하면 안 된다.

예시:

```python
@dataclass(frozen=True, slots=True)
class TagConfig:
    tags: tuple[str, ...]

cfg = TagConfig(("default", "new"))
assert cfg in {cfg}
```

## 4. 외부 입력과 내부 값 객체를 구분한다

```python
def parse_key(payload: dict) -> ProductKey:
    seller = payload.get("seller_id")
    sku = payload.get("sku")
    if not isinstance(seller, str) or not isinstance(sku, str):
        raise ValueError("expected string identifiers")
    return ProductKey(seller.strip(), sku.strip())
```

타입 힌트는 호출자와 정적 분석기에 계약을 알려준다. 외부 JSON 값처럼 신뢰할 수 없는 입력을 읽는 곳에서는 길이, 형식과 값의 범위를 실제로 검사한다.

## 5. 비용을 측정하는 방법

대량의 단순 레코드에 slots를 적용할 때는 인스턴스 수를 동일하게 생성한 후 tracemalloc과 운영체제 RSS를 함께 측정한다. 객체 하나의 sys.getsizeof만으로는 연결된 dict나 다른 객체까지 모두 포함한 실제 메모리를 알기 어렵다. 상속, 직렬화 및 동적 속성 사용 여부도 검토한다.

정리하면 dataclass는 코드 반복을 줄이지만 불변성과 입력 검증, 해시 계약은 프로그램 설계에서 명시해야 한다.



![불변 설정 — before: retries=2 — replace(retries=3) — after=3, before=2](/assets/images/editorial/python-dataclass-frozen-slots-deep-dive.svg)

*불변 설정 개념도 (설명용).*

## 6. frozen과 replace로 변경 이력을 보존한다

작업 설정을 수정할 때 이전 스냅샷을 보존하면 재시도 시 어떤 옵션을 사용했는지 확인할 수 있다. dataclasses.replace는 변경한 필드로 새 객체를 생성하며 __init__과 __post_init__ 검증도 다시 수행한다.

~~~python
from dataclasses import dataclass, replace
@dataclass(frozen=True, slots=True)
class Policy:
    retries: int
    tags: tuple[str,...]
    def __post_init__(self):
        if type(self.retries) is not int or self.retries < 0:
            raise ValueError("nonnegative retry count required")
        if not isinstance(self.tags,tuple) or not all(
                isinstance(x,str) for x in self.tags):
            raise ValueError("tuple of strings required")
before=Policy(2,("standard",))
after=replace(before,retries=3,tags=before.tags+("fast",))
assert before.retries==2 and after.retries==3
assert len({before,after})==2
try:
    replace(before,retries=-1)
except ValueError:
    pass
else:
    raise AssertionError("expected validation")
~~~

단순 replace는 다른 참조형 필드들을 깊게 복사하지 않는다. 불변 컨테이너를 사용하고 생성 시 실제로 검증해 외부 입력이 어노테이션을 위반하는 경우도 차단한다.

## 7. 대량 레코드에서 메모리 측정

~~~python
from dataclasses import dataclass
import tracemalloc
@dataclass
class Plain:
    x: int
    y: int
@dataclass(slots=True)
class Slotted:
    x: int
    y: int
def memory(cls):
    tracemalloc.start()
    try:
        items=[cls(i,i+1) for i in range(10000)]
        size=tracemalloc.get_traced_memory()[1]
        assert len(items)==10000
        return size
    finally:
        tracemalloc.stop()
print(memory(Plain), memory(Slotted))
~~~

두 클래스에 같은 인스턴스 수를 생성하며 리스트 및 정수 비용도 포함된다. 한 Python 실행 환경에서 Plain은 약 1,511,912 bytes, Slotted는 1,188,744 bytes로 측정되었다. 실제 메모리는 Python 버전과 구조에 따라 다르므로 특정 절감 비율을 보장하지 않는다. weakref, 상속과 동적 속성의 필요성을 같이 고려한다.

## 참고 자료

- [Python dataclasses 공식 문서](https://docs.python.org/3/library/dataclasses.html)
- [Python 데이터 모델: __hash__](https://docs.python.org/3/reference/datamodel.html#object.__hash__)
