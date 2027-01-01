---
layout: single
lang: ja
locale: ja-JP
title: "Python sqlite3のトランザクションとロールバック：関連する変更を原子的に実行する"
excerpt: "SQLiteと明示的トランザクションで注文・在庫変更の部分成功を防ぐ方法です。"
description: "SQLiteと明示的トランザクションで注文・在庫変更の部分成功を防ぐ方法です。"
permalink: /ja/python/python-sqlite3-transaction-rollback/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:46:00 +0900
---

## 在庫だけ減って注文が登録されない場合

注文管理プログラムが先に在庫を変更し、注文テーブルへ記録するとします。在庫変更が成功した後、注文挿入時にDBエラーが発生すると二つのテーブルの状態が不整合になります。関連するSQL変更は一つの作業単位にまとめます。

トランザクションは複数のDB操作をまとめて、成功したらコミット、失敗したらロールバックする機能です。SQLiteとPython標準のsqlite3だけでも実習できます。

## 1. サンプルDBの作成

追加パッケージは不要です。Python 3.12以降を使用します。:memory:で一時DBを作成し、autocommit=sqlite3.LEGACY_TRANSACTION_CONTROLとisolation_level=Noneを使い、例の中でSQL BEGIN、COMMIT、ROLLBACKを明示的に制御します。

```python
import sqlite3

conn = sqlite3.connect(
    ":memory:",
    autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL,
    isolation_level=None,
)
conn.execute("CREATE TABLE inventory (id INTEGER PRIMARY KEY, qty INTEGER CHECK(qty >= 0))")
conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, qty INTEGER CHECK(qty > 0))")
conn.execute("INSERT INTO inventory VALUES (1, 10)")
```

初期在庫は10個です。注文IDは主キーなので同じIDを挿入すると整合性エラーになります。

## 2. トランザクション関数の作成

同じファイルの続きに追加します。

```python
def place_order(order_id, quantity):
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("Invalid quantity")

    conn.execute("BEGIN IMMEDIATE")
    try:
        cur = conn.execute(
            "UPDATE inventory SET qty = qty - ? WHERE id = 1 AND qty >= ?",
            (quantity, quantity),
        )
        if cur.rowcount != 1:
            raise ValueError("Insufficient stock")

        conn.execute(
            "INSERT INTO orders (id, qty) VALUES (?, ?)",
            (order_id, quantity),
        )
        conn.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
```

在庫が十分な場合だけUPDATEが反映されるSQL条件を設定します。該当行がなければ例外を送出します。注文INSERTまで成功した場合のみコミットします。値はSQL文字列に連結せず、?によるパラメータバインディングを使います。

## 3. 成功と失敗の結果を確かめる

```python
def show_state():
    qty = conn.execute("SELECT qty FROM inventory WHERE id = 1").fetchone()[0]
    count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    print(f"在庫: {qty}, 注文: {count}")

try:
    place_order(100, 3)
    show_state()
    try:
        place_order(100, 2)  # 既存の注文ID
    except sqlite3.IntegrityError:
        print("重複注文のため失敗、ロールバック実行")
    show_state()
finally:
    conn.close()
```

transaction_demo.pyとして保存し、python transaction_demo.pyを実行します。

```text
在庫: 7, 注文: 1
重複注文のため失敗、ロールバック実行
在庫: 7, 注文: 1
```

二回目の注文では先に在庫を2個減らし、その後で注文IDの重複制約に違反します。ロールバックしたため在庫は7個のまま、注文数も1件のままです。

## 4. 実務での注意点

SQLiteは同時に有効な書き込みトランザクションに制限があります。長時間の書き込みで他の処理が待機または失敗することがあります。データ変更は短時間で済ませ、遅い外部HTTP呼び出しをトランザクション内で行いません。BEGIN IMMEDIATEは開始時に書き込みロックを取得しようとします。実ファイルDBでは適切なタイムアウトとロック競合処理も必要です。

Pythonのバージョンによってトランザクションの設定やデフォルトが異なります。この例では明示的SQL制御と自動トランザクションを混在させません。DBのロールバックは外部APIで完了した決済やファイル送信を取り消しません。別途再試行と重複防止を設計します。

### 追加テスト

数量ゼロ、在庫不足、注文ID重複を個別にテストします。一時ファイルDBに二つの接続を作って競合を発生させ、タイムアウト経路でトランザクションが残らないか確認します。本番のbusy timeoutは要件に合わせて設定します。

## 参考資料

- [Python sqlite3公式文書](https://docs.python.org/3/library/sqlite3.html)
- [SQLite Transaction公式文書](https://www.sqlite.org/lang_transaction.html)
