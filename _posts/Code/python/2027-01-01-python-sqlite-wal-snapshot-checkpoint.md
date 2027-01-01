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
last_modified_at: 2027-01-02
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

## 4. 장기 스냅샷이 체크포인트에 미치는 영향 실습

![작성된 WAL과 오래된 읽기 스냅샷의 관계](/assets/images/editorial/sqlite-wal-checkpoint.svg)

다음 예제는 자동 체크포인트를 잠시 끄고, 읽기 연결이 기존 스냅샷을 유지하는 동안 쓰기 연결에서 반복 커밋합니다. PASSIVE 체크포인트 결과를 확인한 후 읽기 트랜잭션을 끝내고 TRUNCATE를 시도합니다. 실제 운영 DB에 적용하는 설정 변경 예제가 아니라 임시 DB를 활용한 실험입니다.

~~~python
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path

with TemporaryDirectory() as tmp:
    path = Path(tmp)/"test.db"
    w=sqlite3.connect(path,isolation_level=None)
    r=sqlite3.connect(path,isolation_level=None)
    try:
        w.execute("PRAGMA journal_mode=WAL")
        w.execute("PRAGMA wal_autocheckpoint=0")
        w.execute("CREATE TABLE t(x)")
        w.execute("INSERT INTO t VALUES (0)")
        r.execute("BEGIN")
        assert r.execute("SELECT count(*) FROM t").fetchone()[0]==1
        for i in range(1,21):
            w.execute("INSERT INTO t VALUES (?)",(i,))
        status,frames,copied=w.execute(
            "PRAGMA wal_checkpoint(PASSIVE)").fetchone()
        print("during read:",status,frames,copied)
        assert r.execute("SELECT count(*) FROM t").fetchone()[0]==1
        r.execute("COMMIT")
        assert r.execute("SELECT count(*) FROM t").fetchone()[0]==21
        print("after read:",w.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone())
    finally:
        r.close()
        w.close()
~~~

PASSIVE는 기다리지 않고 가능한 프레임을 복사하며 읽기 때문에 일부만 반영될 수 있습니다. 프레임 수의 정확한 값은 페이지 크기와 DB 동작에 따라 다릅니다. TRUNCATE는 조건이 충족되면 WAL 파일을 0바이트로 줄이지만 실제로는 장기 읽기·쓰기 트랜잭션과 경합할 수 있습니다. 요청마다 체크포인트를 강제하지 말고 처리량, 지연, 로그 크기를 측정한 후 정책을 결정합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
