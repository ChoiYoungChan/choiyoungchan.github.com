---
layout: single
lang: ja
locale: ja-JP
title: "Python contextvars：asyncioのリクエストIDを分離する"
excerpt: "ContextVarのset/reset、create_taskでのコンテキスト複製、並行リクエスト間の隔離を再現する。"
description: "ContextVarのset/reset、create_taskでのコンテキスト複製、並行リクエスト間の隔離を再現する。"
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /ja/python/python-contextvars-async-request-context/
---

一つのイベントループ上で多数のHTTPリクエストが交互に実行される際、グローバル変数にIDを書くと別の処理のログや監査記録と混ざることがある。関数の全階層に引数を渡したくない横断的なメタデータにはContextVarを検討する。

![ContextVarのset/reset、create_taskでのコンテキスト複製、並行リクエスト間の隔離を再現する。](/assets/images/coding/2027-01-02-python-contextvars-async-request-context-ja.svg)

## 1. タスクごとの論理コンテキスト

モジュールのグローバル変数はプロセス内で共有される。threading.localはスレッドごとの値を管理するが、一つのスレッドで多数のasyncioタスクが動くため不十分である。ContextVarは現在の論理コンテキストから値を取得する。asyncio.create_taskは生成時点のコンテキストを複製するので、あるタスクのバインディング変更が別のタスクを上書きしない。

setは以前の値を復元できるtokenを返す。finallyでreset(token)を呼び、例外やキャンセルでもスコープを閉じる。tokenは対応する変数とコンテキストで一度だけ使う。

## 2. Python 3.8以降での実行例

二つのリクエストがasyncio.sleep(0)で実行権を手放しても、それぞれの子タスクが正しいIDを取得し、外側に初期値が残ることを確認する。追加パッケージは不要である。

```python
import asyncio
from contextvars import ContextVar

request_id = ContextVar("request_id", default="outside")

async def work():
    await asyncio.sleep(0)
    return request_id.get()

async def handle(name):
    token = request_id.set(name)
    try:
        child = asyncio.create_task(work())
        return await child
    finally:
        request_id.reset(token)

async def main():
    results = await asyncio.gather(handle("A"), handle("B"))
    assert results == ["A", "B"]
    assert request_id.get() == "outside"
    print(results, request_id.get())

asyncio.run(main())
```

**期待される出力**

```text
['A', 'B'] outside
```

## 3. スナップショットと可変オブジェクトの落とし穴

コピーされるのはコンテキストのバインディングで、値の深いコピーではない。同じlistやdictを受け取ったタスクは変更の影響を共有し得る。不変文字列やレコードを使うか、値の所有権を別途管理する。子タスクの生成後に親のバインディングを変更しても、既にコピーされた子の値は変わらない。

リクエスト終了後も動くバックグラウンドタスクは生成時のコンテキストを保持する可能性がある。終了済みのリクエストオブジェクトや認証トークンを長期間保持しない。スレッドプールやプロセスへの伝播は実行方法による。asyncio.to_threadは現在のコンテキストを伝播するが、任意のexecutorや別プロセスで自動的に伝播すると仮定してはいけない。

## 4. 運用ログとテスト

ログフィルターからrequest_id.get()を呼ぶことで、下位の処理へID引数を繰り返し渡す必要がなくなる。ただし認可判定はコンテキスト変数だけに依存せず、明示的なユーザー情報と権限を利用する。

- 100件の並行リクエストを実行し、各結果が入力IDと一致することを確認する。
- 例外やキャンセル後に正しくresetされることを検証する。
- ネストしたset/resetが外側の値を復元するか確認する。
- バックグラウンドタスクは独立したIDまたは明示コンテキストで開始する。

ContextVarはタスク固有のメタデータの伝達を助けるが、共有可変データの同期は別途必要である。

## 参考資料

- [Python / asyncio](https://docs.python.org/3/library/contextvars.html)
