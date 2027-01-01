---
title: "[Python] functools.lru_cache로 반복 계산 줄이기: 캐시 무효화까지"
excerpt: "lru_cache 용량, cache_info, 원본 데이터 변경 시 무효화와 멀티스레드 주의점을 설명합니다."
categories:
  - "python"
tags:
  - "Python"
  - "functools"
  - "cache"
  - "성능"
toc: true
toc_sticky: true
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01 10:11:01 +0900
permalink: /python/python-lru-cache-invalidation/
---

## 동일한 계산이 반복된다면

상품 코드 분석처럼 입력이 같을 때 출력이 동일한 순수 함수는 재계산을 줄일 수 있다. 다만 DB나 파일에서 값이 바뀌는 함수에 무조건 캐시를 적용하면 오래된 데이터가 반환된다.

## 1. 작은 캐시의 동작 확인

```python
from functools import lru_cache

@lru_cache(maxsize=2)
def tax(price: int, rate: int) -> int:
    return price * rate // 100

assert tax(1000, 10) == 100
assert tax(1000, 10) == 100
tax(2000, 10)
tax(3000, 10)
info = tax.cache_info()
assert (info.hits, info.misses, info.currsize) == (1, 3, 2)
tax(1000, 10)  # 첫 항목은 이미 퇴출되어 miss
assert tax.cache_info().misses == 4
tax.cache_clear()
assert tax.cache_info().currsize == 0
```

예제는 별도 패키지 없이 Python 3에서 실행한다. 최대 두 항목을 유지하고, 공간이 부족할 때 최근에 가장 적게 사용한 항목을 퇴출한다.

## 2. 캐시 키에는 변경 조건도 포함한다

세율표 버전처럼 결과를 바꾸는 외부 설정이 있다면 버전을 키에 넣거나 업데이트 시 cache_clear()를 실행한다. 인자로 전달한 값은 hashable이어야 하며, 수정 가능한 list를 그대로 전달할 수 없다.

서버에서는 캐시 크기 제한이 중요하다. maxsize=None은 제한 없는 저장이므로 요청 키가 계속 달라지는 서비스에서 메모리 사용이 커진다.

## 3. 실패하는 적용 사례

- 현재 시각이나 난수를 반환하는 함수: 호출마다 결과가 달라야 한다.
- 사용자별 권한이 다른 결과: 사용자와 권한을 잘못된 키로 공유하면 데이터가 섞일 수 있다.
- async 함수: 코루틴 객체 자체를 캐시하는 것은 완료 결과를 저장하는 것과 다르다.
- 다중 프로세스: lru_cache는 각 프로세스 내부에 존재하며 공유 캐시가 아니다.

캐시 구조 자체가 스레드 안전하게 유지되더라도 동일 키의 첫 계산이 동시에 여러 번 실행될 수 있다. 중복 호출이 치명적인 결제나 외부 변경 작업에는 이 기능을 멱등성 보장으로 사용하지 않는다.

## 참고

- [Python functools 공식 문서](https://docs.python.org/3/library/functools.html#functools.lru_cache)
- [LRU 자료구조](/data-structure/lru-cache-hashmap-linked-list/)
