---
title: "Python SQLite WAL: 읽기 스냅샷과 체크포인트를 이해하기"
excerpt: "SQLite WAL에서 읽기와 쓰기가 공존하는 이유, 장기 읽기 트랜잭션과 체크포인트 비용을 Python으로 재현합니다."
categories:
  - "python"
tags:
  - "Python"
  - "SQLite"
  - "WAL"
  - "Concurrency"
  - "Database"
toc: true
toc_sticky: true
date: 2027-01-01 12:00:10 +0900
last_modified_at: 2027-01-01 12:00:10 +0900
permalink: /python/python-sqlite-wal-snapshot-checkpoint/
---

## 조회하는 동안 데이터가 변경되면?

로컬 업무 앱에서 대시보드 조회와 백그라운드 저장이 겹칠 수 있다. SQLite의 WAL(Write-Ahead Logging) 모드는 변경된 페이지를 별도 로그에 추가하여 읽기와 쓰기가 동시에 진행될 수 있게 한다. 단, 여러 쓰기 트랜잭션이 동시에 커밋하는 기능은 아니다. 하나의 DB에는 한 번에 한 writer만 가능하다.

## 1. 두 연결로 읽기 스냅샷을 재현한다

다음 코드는 임시 파일을 사용하고 트랜잭션 시작과 종료를 명시한다.

```python
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    path = Path(tmp) / "demo.db"
    writer = sqlite3.connect(path, isolation_level=None)
    reader = sqlite3.connect(path, isolation_level=None)
    try:
        assert writer.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
        writer.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY)")
        writer.execute("INSERT INTO jobs VALUES (1)")

        reader.execute("BEGIN")
        print(reader.execute("SELECT count(*) FROM jobs").fetchone()[0])
        writer.execute("BEGIN IMMEDIATE")
        writer.execute("INSERT INTO jobs VALUES (2)")
        writer.execute("COMMIT")
        print(reader.execute("SELECT count(*) FROM jobs").fetchone()[0])
        reader.execute("COMMIT")
        print(reader.execute("SELECT count(*) FROM jobs").fetchone()[0])

        print(writer.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone())
    finally:
        reader.close()
        writer.close()
```

예상되는 처음 세 줄은 1, 1, 2이다. 첫 조회가 시작한 읽기 스냅샷은 다른 연결에서 INSERT를 커밋한 뒤에도 동일하다. COMMIT 이후 새 조회에서는 변경이 반영된다. 마지막 튜플은 체크포인트 상태, WAL 프레임 수, 반영한 프레임 수이며 실행 환경에 따라 달라진다.

## 2. 오래 열린 읽기 연결이 중요한 이유

체크포인트는 WAL의 변경을 DB 파일로 옮기는 작업이다. 다른 연결에서 오래된 스냅샷을 유지하면 체크포인트가 일부 프레임까지밖에 진행하지 못하고 로그가 커질 수 있다. 예를 들어 화면이 열린 동안 보고서 생성 트랜잭션을 유지하는 대신 필요한 데이터를 읽은 후 트랜잭션을 끝내고 변환을 수행한다.

## 3. 운영에서 확인할 지표

- 쓰기 트랜잭션 시간과 SQLITE_BUSY 발생 횟수.
- WAL 크기와 체크포인트 처리 프레임.
- 조회 지연의 중앙값과 상위 95% 지연.
- 전원 손실 시 요구하는 내구성과 synchronous 설정.

busy timeout을 늘리는 것만으로 잠금 원인을 없앨 수 없다. 필요한 작업을 짧은 트랜잭션으로 묶고, 여러 서버가 같은 네트워크 파일시스템의 SQLite 파일을 공유하도록 구성하지 않는다. 실행 중인 DB만 단순 복사하면 WAL에 남은 커밋이 누락될 수 있으므로 일관된 백업은 SQLite backup API 등을 사용한다.

[SQLite WAL 공식 문서](https://www.sqlite.org/wal.html) · [Python sqlite3 문서](https://docs.python.org/3/library/sqlite3.html)
