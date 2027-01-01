---
layout: single
lang: ja
locale: ja-JP
title: "Python SQLite WAL：読み取りスナップショットとチェックポイント"
excerpt: "PythonでSQLite WALの読み取りスナップショットを再現し、長時間の読み取りとチェックポイントの関係を理解する。"
description: "PythonでSQLite WALの読み取りスナップショットを再現し、長時間の読み取りとチェックポイントの関係を理解する。"
permalink: /ja/python/python-sqlite-wal-snapshot-checkpoint/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 12:00:10 +0900
last_modified_at: 2027-01-01 12:00:10 +0900
---

## 読み取り中にデータが更新されたら？

業務アプリではダッシュボードの表示とバックグラウンドの保存が重なることがある。SQLiteのWAL（Write-Ahead Logging）は変更ページを別のログに書くことで読み取りと書き込みの並行実行を可能にする。ただし、複数の書き込みトランザクションを同時に処理できるわけではなく、一つのDBのwriterは同時に一つだけである。

## 1. 二つの接続でスナップショットを再現する

一時ファイルを利用し、トランザクションを明示的に開始・終了する。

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

最初の三行は1、1、2となる。最初の読み取りで確定したスナップショットは、別の接続がINSERTをコミットしても変化しない。COMMIT後の新しい読み取りには変更が反映される。最後のタプルはチェックポイントの状態、WALのフレーム数、反映済みフレーム数で、具体的な値は環境により異なる。

## 2. 長時間続く読み取りの影響

チェックポイントはWALの変更をDBファイルへ戻す処理である。他の接続が古いスナップショットを保持すると、チェックポイントが途中までしか進まずログが肥大化することがある。レポート作成では画面が開いている間ずっとトランザクションを維持せず、必要なデータを取得して終了した後に整形を行う。

## 3. 運用時の確認項目

- 書き込みトランザクションの時間とSQLITE_BUSYの発生頻度。
- WALのサイズとチェックポイント済みフレーム数。
- クエリ遅延の中央値と95パーセンタイル。
- 停電時の耐久性の要件とsynchronousの設定。

busy timeoutを長くしてもロック競合そのものは解消しない。トランザクションは短く保ち、複数サーバーからネットワークファイルシステム上の同じWALデータベースを共有しない。稼働中にDBファイルだけをコピーするとWAL内のコミット済みデータが欠落し得るため、SQLite backup APIなどで整合性のあるバックアップを取得する。

[SQLite WAL公式文書](https://www.sqlite.org/wal.html) · [Python sqlite3公式文書](https://docs.python.org/3/library/sqlite3.html)
