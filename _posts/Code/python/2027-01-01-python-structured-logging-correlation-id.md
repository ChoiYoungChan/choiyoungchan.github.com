---
title: "[Python] 구조화 로그와 Correlation ID: 비동기 요청의 오류를 추적하는 방법"
excerpt: "표준 logging과 contextvars를 이용한 요청 단위 구조화 로그, 비밀값 제외 및 진단 가능한 로그 구성 예제입니다."
categories:
  - python
tags:
  - Python
  - Logging
  - ContextVar
  - Observability
  - Async
toc: true
toc_sticky: true
date: 2027-01-01 01:43:20 +0900
last_modified_at: 2027-01-01 01:43:20 +0900
permalink: /python/python-structured-logging-correlation-id/
---

## 오류 로그가 있어도 어느 요청에서 발생했는지 알 수 없다면?

서버 애플리케이션에 여러 요청이 동시에 들어오면 한 요청의 DB 조회, 처리, 오류 로그가 다른 요청의 로그와 섞인다. Correlation ID를 각 로그에 포함하면 관련 이벤트들을 연결하여 요청 흐름을 추적하는 데 도움이 된다.

로그는 업무 데이터를 그대로 복사하는 장소가 아니다. 사용자 개인정보, 비밀번호, 인증 토큰을 불필요하게 기록하지 않고 진단에 필요한 식별 정보와 상태를 남긴다.

## 1. ContextVar와 JSON 로그 필터

```python
import asyncio
import contextvars
import json
import logging

request_id = contextvars.ContextVar("request_id", default="-")

class CorrelationFilter(logging.Filter):
    def filter(self, record):
        record.request_id = request_id.get()
        return True

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "timestamp": self.formatTime(record),
            "request_id": record.request_id,
            "message": record.getMessage()
        }, ensure_ascii=False)

logger = logging.getLogger("demo")
logger.setLevel(logging.INFO)
logger.propagate = False

handler = logging.StreamHandler()
handler.addFilter(CorrelationFilter())
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)

async def handle(rid):
    token = request_id.set(rid)
    try:
        logger.info("started")
        await asyncio.sleep(0.01)
        logger.info("completed")
    finally:
        request_id.reset(token)

async def main():
    await asyncio.gather(handle("req-001"), handle("req-002"))

asyncio.run(main())
```

각 비동기 작업은 자신의 context에서 request_id 값을 사용한다. 두 로그 흐름이 섞여 출력되더라도 같은 식별자로 검색할 수 있다. finally에서 토큰을 reset하여 다음 작업 범위에 기존 값이 남지 않도록 한다.

## 2. 로그 항목을 설계하는 방법

| 필드 | 용도 |
| --- | --- |
| request_id | 동일 요청의 흐름 연결 |
| operation | 처리 단계 식별 |
| duration_ms | 병목 분석 |
| error_type | 오류 종류 분류 |
| status | 성공 또는 실패 분류 |

ID는 외부 입력을 그대로 무제한 로그에 넣기보다 길이와 형식을 제한하여 처리한다. 여러 서비스에 같은 ID를 전달하는 분산 시스템에서는 추적 헤더 규격과 신뢰 경계도 검토한다.

## 3. 로그에 기록하지 않을 항목

위 formatter는 message를 그대로 출력한다. 따라서 호출자가 메시지에 비밀값을 넣으면 자동으로 보호해 주는 구현이 아니다. API key, 인증 토큰, 개인정보가 있는 원본 입력을 로깅하지 않도록 애플리케이션의 로깅 정책을 정의하고 필요한 필드만 allowlist로 구성한다.

예외 로그에서도 외부 응답 전체, 요청 헤더, DB 연결 문자열을 그대로 출력하면 안 된다. 운영 로그의 보존기간과 접근 권한을 검토한다.

## 4. 검증

async 요청 두 개를 동시에 실행하고 각각의 started·completed 이벤트가 올바른 ID를 포함하는지 검사한다. 예외 경로에도 동일한 ID가 기록되며 context.reset이 실행되는지 확인한다. contextvars 값이 다른 프로세스나 명시적 스레드 풀로 자동 전달된다고 가정하지 않는다. 작업 큐 및 서비스 호출 경계를 지나갈 때는 필요한 추적 정보를 명시적으로 전달한다.

## 참고 자료

- [Python logging 공식 문서](https://docs.python.org/3/library/logging.html)
- [Python contextvars](https://docs.python.org/3/library/contextvars.html)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)
