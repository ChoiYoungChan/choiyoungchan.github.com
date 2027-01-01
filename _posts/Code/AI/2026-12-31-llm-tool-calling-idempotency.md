---
title: "[AI] LLM Tool Calling 오류 방지 방법: 멱등성과 상태 머신"
excerpt: "AI 에이전트의 도구 호출이 반복되거나 중단될 때 중복 작업을 방지하는 멱등성 키와 상태 관리 방법을 Python으로 구현합니다."
categories:
  - AI
tags:
  - "AI Agent"
  - "Tool Calling"
  - "Idempotency"
  - "State Machine"
  - "Python"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /ai/llm-tool-calling-idempotency/
---

## AI가 같은 도구를 두 번 호출하면 어떤 문제가 생길까요?

AI 에이전트 시스템에서는 언어 모델이 상황에 따라 검색, 데이터 조회, 보고서 생성 등의 작업을 요청할 수 있습니다. 이를 Tool Calling 또는 Function Calling이라고 합니다.

예를 들어 보고서를 생성하도록 요청했는데, 처리 결과를 받기 전에 네트워크 연결이 끊어졌다고 가정해 봅시다. 재시도하면 정상 처리될 수도 있지만 이미 생성한 보고서를 다시 생성할 가능성도 있습니다. 외부 서비스에 레코드를 추가하는 작업이라면 중복 데이터가 발생할 수 있습니다.

## Tool Calling의 구조

```text
사용자 요청
  → 모델이 필요한 도구를 선택
  → 애플리케이션이 인자와 요청을 검증
  → 실제 도구 실행
  → 실행 결과를 모델에 전달
  → 모델이 다음 단계 또는 최종 답변 생성
```

모델이 실행 요청을 했다고 도구 실행이 성공한 것은 아닙니다. 실제 결과는 애플리케이션에서 관리해야 합니다.

## 멱등성(Idempotency)이란?

동일한 작업을 여러 번 요청하더라도 의도한 효과가 처음 실행과 같도록 설계하는 것입니다.

업무 ID가 `JOB-001`인 보고서 생성에서 최초 요청이 성공했다면 같은 요청에서는 새 파일을 만드는 대신 기존 결과를 반환할 수 있습니다.

## Python을 이용한 중복 방지 예제

아래 코드는 외부 API를 호출하지 않는 개념 검증용 예제입니다.

```python
jobs = {}
created_documents = []

def create_report(job_id, title):
    # 동일 작업의 ID가 존재하면 기존 결과를 반환한다.
    if job_id in jobs:
        existing = jobs[job_id]
        if existing["title"] != title:
            raise ValueError("Job ID already used with other input")
        return existing

    result = {
        "job_id": job_id,
        "title": title,
        "status": "SUCCEEDED",
        "document_id": f"DOC-{len(created_documents) + 1}"
    }
    created_documents.append(result["document_id"])
    jobs[job_id] = result
    return result

first = create_report("JOB-001", "품질 보고서")
second = create_report("JOB-001", "품질 보고서")

print(first["document_id"])
print(second["document_id"])
print("Created:", len(created_documents))
```

예상 결과:

```text
DOC-1
DOC-1
Created: 1
```

같은 요청을 두 번 처리했지만 실제 생성된 문서는 하나입니다. 같은 ID에 다른 제목을 넣으면 실행하지 않고 오류를 발생시킵니다.

## 상태 머신을 이용한 실행 상태 관리

성공과 실패만 기록하는 것보다 작업이 어느 상태에 있는지 명확히 관리하는 것이 좋습니다.

| 상태 | 의미 |
| --- | --- |
| PENDING | 실행 대기 중 |
| RUNNING | 실제 실행 중 |
| SUCCEEDED | 결과 확인 완료 |
| FAILED | 실패 확인 |
| UNKNOWN | 외부 실행 결과를 확인하지 못함 |

```text
PENDING → RUNNING → SUCCEEDED
                  ├→ FAILED
                  └→ UNKNOWN
```

특히 UNKNOWN 상태가 중요합니다. 외부 서비스가 요청을 처리했지만 응답을 반환하지 못했을 때 단순 실패로 간주하고 즉시 재시도하면 중복 작업이 발생할 수 있습니다. 먼저 기존 작업 ID 또는 외부 서비스 결과 기록으로 실제 수행 여부를 조회합니다.

## 실제 서비스에서는 어떻게 구현해야 할까요?

이 예제는 데이터가 메모리에 저장되므로 프로그램을 종료하면 사라집니다. 여러 요청이 동시에 실행되는 경우에도 중복을 방지하지 못합니다. 운영 환경에서는 다음 요소를 고려합니다.

- 업무 ID에 데이터베이스 고유 제약조건(Unique Constraint)을 적용합니다.
- 작업 상태, 입력 데이터 해시, 실행 결과를 지속적으로 저장합니다.
- 여러 프로세스가 동일 작업을 동시에 획득하지 않도록 원자적인 상태 전환을 사용합니다.
- 외부 서비스가 멱등성 키를 지원하면 동일 업무에 같은 키를 사용합니다.
- 처리 결과가 불확실하다면 재시도 전 실행 여부를 확인합니다.

모델의 도구 선택 능력과 애플리케이션이 중복 없이 정확히 실행하는 능력은 별개입니다. 안정적인 AI 에이전트를 개발하려면 실행 단계에 상태 관리와 결과 검증 구조를 두어야 합니다.


## 영속 작업 ID와 UNKNOWN 상태 재조정

![영속 작업 ID와 UNKNOWN 상태 재조정](/assets/images/editorial/ai-llm-tool-calling-idempotency-deep-dive.svg)

작업 ID는 모델이 매번 새로 만드는 임의 ID보다 애플리케이션이 논리적 업무 요청에 연결해 보존하는 것이 중요합니다. 같은 고객의 서로 다른 두 주문을 입력 텍스트가 같다는 이유로 하나로 합치면 안 됩니다. SQLite의 유일 키와 입력 해시로 중복 예약을 막는 학습용 예제입니다.

~~~python
import sqlite3, json, hashlib
db=sqlite3.connect(":memory:")
db.executescript("CREATE TABLE jobs(key TEXT PRIMARY KEY, hash TEXT, state TEXT, result TEXT);")
def claim(key, args):
    fingerprint=hashlib.sha256(json.dumps(args,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    with db:
        inserted=db.execute("INSERT OR IGNORE INTO jobs VALUES(?,?,?,NULL)",(key,fingerprint,"RUNNING")).rowcount
        h,state,result=db.execute("SELECT hash,state,result FROM jobs WHERE key=?",(key,)).fetchone()
        if h!=fingerprint: raise ValueError("key reused")
        return (bool(inserted),state,result)
assert claim("tenant1/job1",{"title":"A"})==(True,"RUNNING",None)
assert claim("tenant1/job1",{"title":"A"})==(False,"RUNNING",None)
with db: db.execute("UPDATE jobs SET state='UNKNOWN' WHERE key=? AND state='RUNNING'",("tenant1/job1",))
assert claim("tenant1/job1",{"title":"A"})==(False,"UNKNOWN",None)
# reconciliation found external report ID, never blindly repeat creation
with db: db.execute("UPDATE jobs SET state='SUCCEEDED',result=? WHERE key=? AND state='UNKNOWN'",("R42","tenant1/job1"))
assert claim("tenant1/job1",{"title":"A"})==(False,"SUCCEEDED","R42")
try: claim("tenant1/job1",{"title":"different"})
except ValueError: pass
else: raise AssertionError("input conflict")
~~~

첫 호출만 실행 권한을 얻고 동일 키 두 번째 호출은 기존 RUNNING을 받습니다. 외부 결과를 잃으면 UNKNOWN에 머물며 확인 후 R42를 기록합니다. 다른 입력으로 같은 ID를 재사용하면 오류입니다. 실제 운영은 여러 연결과 worker를 다루므로 트랜잭션 격리, 임대 만료, fencing generation, tenant별 고유 키를 적용합니다. 외부 생성 성공과 DB 기록 사이의 원자성은 유일 키만으로 보장되지 않으므로 downstream 멱등 키 또는 결과 조회가 필요합니다. 개인정보가 포함된 요청의 해시·로그는 접근과 보존 범위를 제한합니다.

## 참고 자료

- [OpenAI API: Function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [Python SQLite 트랜잭션과 롤백](/python/python-sqlite3-transaction-rollback/)

[Top](#){: .btn .btn--primary }{: .align-right}
