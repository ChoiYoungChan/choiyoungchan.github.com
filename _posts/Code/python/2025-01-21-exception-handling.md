---
title: "[Python] 파이썬 예외 처리(Exception Handling) 완벽 가이드: 안정적인 프로그램 작성을 위한 필수 기술, 초보자도 쉽게 이해하는 방법"
excerpt: Exception Handling

categories:
  - python
tags:
  - [python, Exception Handling, 예외 처리, 파이썬]

toc: true
toc_sticky: true
 
date: 2024-09-07
last_modified_at: 2027-01-02
---

# 파이썬 예외 처리(Exception Handling) 완벽 가이드: 안정적인 프로그램 작성을 위한 필수 기술, 초보자도 쉽게 이해하는 방법

파이썬 예외 처리(Exception Handling)는 프로그램 실행 중에 발생할 수 있는 오류(예외)를 처리하여 프로그램이 갑작스럽게 종료되는 것을 방지하고, 안정적으로 실행될 수 있도록 하는 기술입니다. 예외 처리를 통해 예상치 못한 상황에서도 프로그램이 정상적으로 작동하도록 만들 수 있습니다. 이 글에서는 파이썬 예외 처리의 개념, 사용법, 다양한 활용법을 예제 코드와 함께 자세히 설명합니다.

## 1. 예외(Exception)란 무엇인가?

예외는 프로그램 실행 중에 발생하는 오류를 의미합니다. 예를 들어, 존재하지 않는 파일을 열려고 하거나, 0으로 숫자를 나누는 경우 예외가 발생합니다. 예외가 발생하면 해당 실행 흐름이 중단되어 호출 스택을 따라 적절한 처리기를 찾습니다. 처리되지 않은 예외는 traceback과 함께 프로그램을 종료할 수 있습니다.

## 2. 예외 처리 기본 문법: try, except

`try` 블록에는 예외가 발생할 가능성이 있는 코드를 작성하고, `except` 블록에는 예외가 발생했을 때 실행할 코드를 작성합니다.

```python
try:
    # 예외 발생 가능성이 있는 코드
    result = 10 / 0
except ZeroDivisionError:
    # 예외 처리 코드
    print("0으로 나눌 수 없습니다.")
```

위 예제에서 `10 / 0`은 `ZeroDivisionError` 예외를 발생시키므로, `except` 블록의 코드가 실행되어 "0으로 나눌 수 없습니다."가 출력됩니다.

## 3. 다양한 예외 처리

### 3.1. 여러 개의 except 블록

하나의 `try` 블록에 여러 개의 `except` 블록을 사용하여 다양한 예외를 처리할 수 있습니다.

```python
try:
    num = int(input("숫자를 입력하세요: "))
    result = 10 / num
    print(result)
except ValueError:
    print("잘못된 입력입니다. 숫자를 입력하세요.")
except ZeroDivisionError:
    print("0으로 나눌 수 없습니다.")
```

### 3.2. 모든 예외 처리: except Exception

`except Exception`을 사용하여 일반 애플리케이션 예외를 처리할 수 있습니다. 하지만 특정 예외에 대한 처리가 필요하다면 구체적인 예외를 명시하는 것이 좋습니다.

```python
try:
    # 예외 발생 가능성이 있는 코드
    ...
except Exception as e:
    print(f"예외 발생: {e}")
```

### 3.3. else 블록

`else` 블록은 `try` 블록에서 예외가 발생하지 않았을 때 실행됩니다.

```python
try:
    num = int(input("숫자를 입력하세요: "))
    result = 10 / num
except ValueError:
    print("잘못된 입력입니다. 숫자를 입력하세요.")
except ZeroDivisionError:
    print("0으로 나눌 수 없습니다.")
else:
    print(f"결과: {result}")
```

### 3.4. finally 블록

`finally` 블록은 예외 발생 여부와 상관없이 정상적인 스택 해제 과정에서 실행됩니다(강제 프로세스 종료 등은 예외). 파일 닫기, 네트워크 연결 종료 등 자원 해제에 사용됩니다.

```python
try:
    f = open("test.txt", "r")
    data = f.read()
    print(data)
except FileNotFoundError:
    print("파일을 찾을 수 없습니다.")
finally:
    if 'f' in locals():
        f.close()
```

## 4. 사용자 정의 예외

`Exception` 클래스를 상속받아 사용자 정의 예외를 만들 수 있습니다.

```python
class MyError(Exception):
    def __init__(self, message):
        self.message = message

try:
    raise MyError("사용자 정의 예외 발생")
except MyError as e:
    print(f"사용자 정의 예외: {e.message}")
```

## 5. 예외 처리 활용 예시

### 5.1. 파일 입출력 오류 처리

```python
try:
    with open("data.txt", "r", encoding="utf-8") as f:
        data = f.read()
except FileNotFoundError:
    print("파일을 찾을 수 없습니다.")
except IOError:
    print("파일 입출력 오류 발생")
```

### 5.2. 네트워크 통신 오류 처리

```python
import requests

try:
    response = requests.get("https://www.example.com", timeout=10)
    response.raise_for_status()  # HTTP 오류 발생 시 예외 발생
except requests.exceptions.RequestException as e:
    print(f"네트워크 오류: {e}")
```

## 6. 결론

파이썬 예외 처리는 안정적인 프로그램 작성을 위한 필수 기술입니다. `try`, `except`, `else`, `finally` 블록과 사용자 정의 예외를 활용하여 다양한 예외 상황에 대처하고, 견고한 파이썬 프로그램을 개발할 수 있습니다.
<br><br>

## 7. 예외를 다시 발생시키기와 원인 연결

비즈니스 계층에서는 저수준 오류를 업무에 맞는 예외로 변환하되 원인을 보존합니다.

```python
class ConfigError(Exception):
    pass

def parse_port(raw: str) -> int:
    try:
        port = int(raw)
    except ValueError as exc:
        raise ConfigError("포트는 정수여야 합니다") from exc
    if not 1 <= port <= 65535:
        raise ConfigError("포트 범위가 잘못되었습니다")
    return port

assert parse_port("8080") == 8080
try:
    parse_port("abc")
except ConfigError as exc:
    assert isinstance(exc.__cause__, ValueError)
```

예외 처리기가 단순히 로그만 남긴 뒤 성공값을 반환하면 호출자는 장애를 구분할 수 없습니다. 처리할 수 있는 예외만 잡고, 그 외에는 `raise`로 원래 traceback을 유지합니다. 네트워크 재시도는 연결 장애 등 일시적 원인에 대해 횟수와 시간 제한을 정한 뒤 적용해야 합니다.

참고: [Python 공식 튜토리얼: Errors and Exceptions](https://docs.python.org/3/tutorial/errors.html)

## 8. 실패 원인별 상태를 보존하는 파일 작업

예외 처리는 오류를 숨기는 기법이 아니라 실패 후에도 프로그램의 상태를 일관되게 만드는 방법이다. 예를 들어 설정 파일을 쓰다가 예외가 발생하면 기존 파일을 보존해야 한다. 같은 디렉터리의 별도 임시 파일을 사용해 쓰기와 검증이 끝난 뒤 교체한다.

![예외가 발생해도 이전 파일을 유지하기](/assets/images/editorial/python-exception-handling-deep-dive.svg)

*임시 파일 쓰기 → 검증 성공 → replace → 실패 → 임시 파일 정리*

~~~python
from pathlib import Path
from tempfile import TemporaryDirectory
import os
def save(path, data):
    tmp=path.with_suffix(".tmp")
    try:
        if not isinstance(data,str) or not data:
            raise ValueError("empty config")
        tmp.write_text(data,encoding="utf-8")
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)
with TemporaryDirectory() as d:
    p=Path(d)/"config.txt"
    save(p,"old")
    try: save(p,"")
    except ValueError: pass
    assert p.read_text()=="old"
    save(p,"new")
    assert p.read_text()=="new"
    assert not p.with_suffix(".tmp").exists()
    print("old preserved, new committed")
~~~

실제 서비스에서 고정 임시 파일명은 동시 쓰기와 충돌하므로 고유 임시 파일을 만들고 경쟁 쓰기에 대한 락 또는 버전 검사를 적용한다. os.replace는 같은 파일시스템 내 이름 교체를 제공하지만 전원 장애까지 보장하는 영속성은 별도의 파일·디렉터리 동기화 정책이 필요하다. Exception은 일반 애플리케이션 예외를 처리하지만 KeyboardInterrupt나 SystemExit는 BaseException 계열이어서 잡지 않는다.


[Top](#){: .btn .btn--primary }{: .align-right}
