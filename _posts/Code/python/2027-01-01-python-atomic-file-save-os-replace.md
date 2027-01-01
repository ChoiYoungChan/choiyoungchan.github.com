---
title: "[Python] 임시 파일과 os.replace로 파일 저장 중단에 대비하는 방법"
excerpt: "원본 설정 파일이 부분 저장으로 손상되는 위험을 줄이는 동일 디렉터리 임시 파일, fsync와 교체 검증 예제입니다."
categories:
  - python
tags:
  - Python
  - File IO
  - Atomic Replace
  - pathlib
  - JSON
toc: true
toc_sticky: true
date: 2027-01-01 00:37:49 +0900
last_modified_at: 2027-01-02 03:40:00 +0900
permalink: /python/python-atomic-file-save-os-replace/
---

## 저장 버튼을 누른 순간 프로그램이 종료되면?

기존 설정 파일을 write 모드로 열면 이전 파일의 내용이 잘릴 수 있다. 새로운 JSON을 다 쓰기 전에 프로세스가 종료된다면 불완전한 파일 때문에 다음 실행에 실패할 수 있다.

원본을 직접 덮어쓰기보다 같은 디렉터리에 임시 파일을 작성하고 유효성을 확인한 후 파일 이름을 원자적으로 교체하는 방식으로 이런 문제를 줄일 수 있다. 다만 전원 손실과 파일 시스템의 지속성까지 보장하려면 별도 계약 및 환경 확인이 필요하다.

## 1. Python 구현

```python
import json
import os
import tempfile
from pathlib import Path

def save_json(path: Path, value: dict) -> None:
    path = Path(path)
    encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
    temporary = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8",
            dir=path.parent, prefix=f".{path.name}.",
            delete=False
        ) as f:
            temporary = Path(f.name)
            f.write(encoded)
            f.flush()
            os.fsync(f.fileno())

        # 닫힌 파일이 올바른 JSON인지 확인하고 교체
        with temporary.open(encoding="utf-8") as f:
            json.load(f)

        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
```

임시 파일을 대상 경로와 동일한 디렉터리에 만들면 서로 다른 파일 시스템 간 rename으로 인해 교체가 실패하는 문제를 줄인다. Windows에서도 열린 임시 파일을 닫은 뒤 교체하는 순서를 사용한다.

## 2. 동작 테스트

```python
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    p = Path(folder) / "settings.json"
    save_json(p, {"language": "ko", "zoom": 100})
    save_json(p, {"language": "en", "zoom": 125})
    assert json.loads(p.read_text(encoding="utf-8"))["zoom"] == 125

    before = p.read_bytes()
    try:
        save_json(p, {"invalid": float("nan")})
    except ValueError:
        pass
    assert p.read_bytes() == before
```

두 번째 검증에는 직렬화 실패를 넣고 기존 파일이 유지되는지 확인한다. 더 강한 테스트가 필요하면 임시 파일 쓰기 실패 및 os.replace 실패 상황을 mock으로 재현한다. 실제 프로세스를 강제 종료하는 실험은 폐기 가능한 테스트 디렉터리에서만 실행한다.

## 3. 원자적 교체와 durable 저장은 다르다

os.replace가 성공하면 지원되는 조건에서 대상 파일의 이름이 교체된다. 읽는 쪽이 중간에 절반만 작성된 새 파일을 보지 않도록 한다는 의미다. 하지만 파일 시스템이나 드라이브가 전원 손실에 대해 모든 데이터를 지속시키는가는 별도 문제다.

POSIX 환경에서 교체 후 부모 디렉터리 fsync가 필요한 경우가 있으며 파일 시스템별 보장이 다르다. 파일 권한이나 소유권, ACL, 메타데이터도 새 임시 파일의 조건과 달라질 수 있으므로 필요한 애플리케이션에서는 보존 정책을 추가한다.

## 4. 동시 저장 문제

두 프로세스가 동시에 같은 설정 파일을 교체하면 각각의 파일은 완전할 수 있지만 마지막 교체가 이전 변경을 덮을 수 있다. 여러 작성자를 지원해야 한다면 파일 잠금 또는 버전 기반 compare-and-swap 등의 설계가 필요하다. 이 방법은 다중 파일 전체의 데이터베이스 트랜잭션을 대체하지 않는다.


![새 파일이 완성되기 전에는 읽는 쪽에서 기존 파일을 그대로 본다.](/assets/images/editorial/python-python-atomic-file-save-os-replace-deep-dive.svg)

*새 파일이 완성되기 전에는 읽는 쪽에서 기존 파일을 그대로 본다.*

## 5. 교체 실패와 디렉터리 동기화 테스트

디스크 잠금이나 권한 때문에 replace가 실패했을 때 기존 데이터가 남고 임시 파일이 정리되는지 실제 파일을 이용해 확인한다. 위 save_json과 import에 이어 실행한다.

~~~python
from unittest.mock import patch
from tempfile import TemporaryDirectory

with TemporaryDirectory() as d:
    p = Path(d) / "settings.json"
    save_json(p, {"version": 1})
    with patch("os.replace", side_effect=PermissionError("locked")):
        try:
            save_json(p, {"version": 2})
        except PermissionError:
            pass
        else:
            raise AssertionError("replace failure expected")
    assert json.loads(p.read_text()) == {"version":1}
    assert list(Path(d).iterdir()) == [p]
~~~

POSIX에서 전원 손실까지 고려한 저장은 replace 뒤 부모 디렉터리를 열어 fsync를 수행하는 방식도 사용한다. 단 디렉터리 fsync를 모든 OS와 파일시스템에서 동일하게 지원한다고 가정하면 안 된다. 교체 자체는 완료됐지만 디렉터리 동기화에서 오류가 발생하는 경우 호출자는 단순히 "저장되지 않음"이라고 단정하지 말고 실제 파일을 확인해야 한다.

Windows에서 다른 프로세스가 파일을 삭제 공유 없이 열고 있다면 교체가 실패할 수 있다. 짧은 제한적 재시도와 오류 표시를 선택하되 무한 재시도하지 않는다. 여러 작성자가 version 검사 후 동시에 덮어쓰는 문제는 이 코드만으로 방지할 수 없으므로 버전 검사와 저장을 동일 잠금 안에서 수행하거나 SQLite 등 트랜잭션 저장소로 옮긴다.

## 참고 자료

- [Python os.replace](https://docs.python.org/3/library/os.html#os.replace)
- [Python os.fsync](https://docs.python.org/3/library/os.html#os.fsync)
- [Python tempfile](https://docs.python.org/3/library/tempfile.html)