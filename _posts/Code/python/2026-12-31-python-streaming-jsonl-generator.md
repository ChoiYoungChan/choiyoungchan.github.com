---
title: "[Python] Generator로 대용량 JSONL 파일 스트리밍 처리하기"
excerpt: "yield 기반 생성기, JSON Lines 파싱, 메모리 복잡도, 오류 행 분리 및 tracemalloc 측정을 실습합니다."
categories:
  - python
tags:
  - Python
  - Generator
  - JSONL
  - Streaming
  - Memory
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /python/python-streaming-jsonl-generator/
---

## 대용량 파일은 전체를 메모리에 올릴 필요가 없다

로그 파일이나 데이터셋을 분석하는 코드가 `readlines()`로 모든 행을 읽고 리스트에 저장하면 파일이 커질수록 메모리 요구량도 증가한다. 처리 결과가 단순 통계나 변환 파일이라면 한 행씩 읽고 바로 처리하는 것이 효율적이다.

JSON Lines(JSONL)은 한 줄이 하나의 JSON 값인 형식이다. 각 줄을 독립적으로 파싱할 수 있으므로 생성기(generator)로 처리하기 편하다. 반면 하나의 JSON 배열로 된 파일을 줄 단위로 처리하는 방법은 일반적으로 올바르지 않다.

## 1. 정상 레코드와 오류를 분리하는 생성기

```python
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

def records(path: Path) -> Iterator[tuple[int, dict[str, Any] | None]]:
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, start=1):
            try:
                value = json.loads(line)
                if not isinstance(value, dict):
                    yield line_no, None
                else:
                    yield line_no, value
            except json.JSONDecodeError:
                yield line_no, None

def summarize(path: Path) -> tuple[int, int, int]:
    valid = invalid = total = 0
    for line_no, item in records(path):
        if item is None or type(item.get("amount")) is not int:
            invalid += 1
            print(f"invalid line: {line_no}")
            continue
        valid += 1
        total += item["amount"]
    return valid, invalid, total
```

`yield`에서 함수의 실행이 잠시 중단되고 다음 요청 시 이어진다. 레코드를 별도 리스트에 모으지 않기 때문에 대형 파일도 한 행씩 처리된다. 이 예제의 금액은 정수 단위 값이라고 정했으며, 실제 회계 데이터에서 소수점이 필요하다면 Decimal 또는 최소 통화 단위 정수를 사용하는 것이 좋다.

## 2. 입력을 만들어 검증하기

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    p = Path(tmp) / "data.jsonl"
    p.write_text(
        '{"amount": 10}\n'
        '{"amount": 20}\n'
        'not-json\n'
        '{"amount": true}\n'
        '[]\n',
        encoding="utf-8"
    )
    assert summarize(p) == (2, 3, 30)
```

불리언은 Python에서 int의 하위 타입이므로 단순 `isinstance(amount, int)`는 True까지 통과시킨다. 엄격한 정수 필드 계약에는 위처럼 타입을 직접 비교하는 방식이 적합하다.

## 3. 복잡도 비교

입력의 총 바이트 수를 N, 가장 긴 행의 길이를 L이라고 하자. 파싱 대상 JSON 객체 크기가 행 길이에 비례한다면 스트리밍의 작업 메모리는 대략 O(L)이다. 전체 리스트에 행을 누적하면 O(N)의 공간을 요구한다. 둘 다 입력을 읽고 파싱하므로 시간은 일반적으로 입력 크기에 비례하지만, 객체를 저장하는 쪽은 추가 할당과 GC 비용이 생길 수 있다.

단, 한 줄 자체가 수 GB라면 스트리밍도 그 줄을 통째로 읽어야 한다. 로그 입력의 최대 레코드 크기 제한이 필요한 이유다.

## 4. 메모리 측정 실습

```python
import tracemalloc

tracemalloc.start()
summarize(Path("data.jsonl"))
_, peak = tracemalloc.get_traced_memory()
print(f"Python allocations peak: {peak / 1024**2:.2f} MiB")
tracemalloc.stop()
```

같은 입력을 리스트로 읽는 구현과 비교하되 로그 출력, Python 버전, 입력 내용 및 실행 환경을 고정한다. tracemalloc은 추적되는 Python 할당을 측정하므로 운영체제 RSS와 항상 일치하지 않는다.

## 5. 실무에서 흔한 실수

- 생성기를 `list(records(path))`로 변환하면 메모리 절감 장점이 사라진다.
- 생성기는 한 번 소비하면 다시 사용할 수 없다. 두 번째 통계가 필요하면 자료를 다시 읽거나 첫 소비에서 두 통계를 함께 갱신한다.
- 중간에 반복을 종료하면 생성기의 파일 자원 정리가 늦어질 수 있다. 필요한 경우 `contextlib.closing`으로 명시적으로 닫는다.
- 불량 행을 조용히 무시하지 않고 오류 건수와 행 번호를 기록한다.

데이터셋 처리는 모든 객체를 메모리에 보유해야 하는지 먼저 판단하고, 필요하지 않다면 읽기와 변환을 연결한 스트리밍 파이프라인을 선택하는 것이 좋다.


## 최대 행 길이 제한과 메모리 측정

![최대 행 길이 제한과 메모리 측정](/assets/images/editorial/python-python-streaming-jsonl-generator-deep-dive.svg)

한 레코드 자체가 매우 크면 파일을 줄 단위로 읽어도 메모리 폭증이 발생할 수 있습니다. 바이너리 readline(size)를 사용해 행 단위 크기 제한을 걸고 초과 행은 다음 줄바꿈까지 작은 조각으로 읽어 버립니다. 이 예제에서는 줄바꿈 포함 128바이트 제한을 사용합니다.

~~~python
import json, tempfile, tracemalloc
from pathlib import Path
def bounded_lines(path,limit=128):
    with path.open("rb") as f:
        while True:
            raw=f.readline(limit+1)
            if not raw: break
            if len(raw)>limit:
                while raw and not raw.endswith(b"\n"):
                    raw=f.readline(limit+1)
                yield None
                continue
            try: yield json.loads(raw.decode("utf-8"))
            except (ValueError,UnicodeError): yield None
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"x.jsonl"
    p.write_bytes(b'{"amount":1}\n'+b'x'*1024+b'\n'+b'{"amount":2}\n')
    assert list(bounded_lines(p))==[{"amount":1},None,{"amount":2}]
    p.write_text('{"amount":1}\n'*50000)
    def peak(fn):
        tracemalloc.start()
        result=fn()
        _,m=tracemalloc.get_traced_memory()
        tracemalloc.stop()
        return result,m
    a,x=peak(lambda:sum(row["amount"] for row in bounded_lines(p)))
    b,y=peak(lambda:sum(row["amount"] for row in list(bounded_lines(p))))
    assert a==b==50000 and x<y
    print("stream peak",x,"list peak",y)
~~~

큰 오류 행 다음의 정상 레코드가 보존되는지 검증합니다. 이후 50,000개 행에서 streaming sum과 list 누적의 peak Python heap을 잽니다. 실제 한 번의 Python 실행에서 합계는 모두 50,000이었고 스트리밍 peak 6,440바이트, 리스트 peak 11,992,114바이트를 기록했습니다. 환경에 따라 달라집니다. tracemalloc 측정에는 추적 비용이 있고 OS RSS는 별도로 관찰합니다. 실제 로그는 오류 위치와 유형을 기록하고 불량 행 원본을 보존할지 데이터 보호 규칙을 선택해야 합니다. 압축 입력 또한 압축 해제된 바이트 기준 상한을 적용하고, 파싱한 객체의 중첩 깊이와 부정확한 수치 입력을 별도로 검사합니다.

## 참고 자료

- [Python 언어 레퍼런스: yield expressions](https://docs.python.org/3/reference/expressions.html#yield-expressions)
- [Python json 모듈](https://docs.python.org/3/library/json.html)
- [Python tracemalloc](https://docs.python.org/3/library/tracemalloc.html)

[Top](#){: .btn .btn--primary }{: .align-right}
