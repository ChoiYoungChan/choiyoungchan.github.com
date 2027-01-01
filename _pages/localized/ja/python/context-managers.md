---
layout: single
lang: ja
locale: ja-JP
title: "Python Context Manager：withによる確実なリソース管理"
excerpt: "enter・exit、contextlibを用いファイル・ソケット・ロック・SQLiteを正しく管理します。"
description: "enter・exit、contextlibを用いファイル・ソケット・ロック・SQLiteを正しく管理します。"
permalink: /ja/python/context-managers/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## ブロック前後の資源管理

コンテキストマネージャーはwith文の前後に準備・後処理を実行し、ファイル、ソケット、ロックの管理を簡潔にします。

## 1. with文

```python
with open("my_file.txt", "w", encoding="utf-8") as f:
    f.write("Hello, World!")
```

__enter__はブロックに入る前に実行され、asに渡す値を返せます。__exit__は終了時に例外情報を受け取ります。そのコンテキストの__enter__が失敗したときは__exit__を実行しません。

## 2. 独自クラス

```python
class MyContextManager:
    def __enter__(self):
        print("Entering context")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print("Exiting context")

with MyContextManager() as manager:
    print("Inside context")
```

__exit__が真値を返すと例外を抑制します。NoneまたはFalseなら通常どおり伝播します。

## 3. contextlib

contextmanagerはジェネレータをコンテキストマネージャーに変換し、closingはclose()を持つオブジェクトを包みます。

```python
from contextlib import contextmanager

@contextmanager
def my_context_manager():
    print("開始")
    try:
        yield
    finally:
        print("終了")

with my_context_manager():
    print("ブロック内")
```

finallyが重要です。yieldの直後に処理を書くだけではブロック内の例外時に実行されません。

## 4. 活用

### ファイル

```python
with open("my_file.txt", "r", encoding="utf-8") as f:
    contents = f.read()
    print(contents)
```

### ソケット

```python
import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.settimeout(5)
    s.connect(("www.example.com", 80))
    # 通信コード
```

ブロックを抜けるとソケットを閉じます。接続動作だけのデモです。

### スレッドロック

```python
import threading

lock = threading.Lock()
with lock:
    # スレッドセーフな区間
    pass
```

### SQLiteトランザクションと接続の寿命

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as conn:
    with conn:
        conn.execute("CREATE TABLE items(id INTEGER PRIMARY KEY)")
        conn.execute("INSERT INTO items VALUES(1)")
```

SQLite Connectionのコンテキストマネージャーはコミット・ロールバックを行いますが、接続を閉じません。closingが接続寿命を管理します。大量のDB資源を扱う場合に重要な区別です。

## 5. 練習

各ブロック内で例外を発生させて解放を確認します。予想外の例外を無意識に抑制していないか検証し、ハンドルを渡す場合も資源の所有者を明確にします。

## 参考資料

- [Python contextlib](https://docs.python.org/3/library/contextlib.html)
- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html)
