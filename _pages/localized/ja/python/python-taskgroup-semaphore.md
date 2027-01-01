---
layout: single
lang: ja
locale: ja-JP
title: "Python asyncio TaskGroupとSemaphore：タスクの寿命と同時実行数を管理する"
excerpt: "Python 3.11の構造化並行処理、失敗伝播、同時実行数と要求タイムアウトを実習します。"
description: "Python 3.11の構造化並行処理、失敗伝播、同時実行数と要求タイムアウトを実習します。"
permalink: /ja/python/python-taskgroup-semaphore/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:53:00 +0900
---

## 非同期タスクをすべて開始すれば処理量は増えるのか

100件のAPI要求を同時に開始すると接続数、サーバー負荷、外部APIの割当量を超えることがあります。一つの失敗後に他のタスクがバックグラウンドに残る問題も考慮します。

Python 3.11のTaskGroupは複数タスクの寿命を一つのブロックで管理し、Semaphoreは指定区間の同時実行数を制限します。

## 1. 同時に最大4件だけ処理する

```python
import asyncio

async def fetch_one(i: int) -> str:
    await asyncio.sleep(0.05)
    return f"result-{i}"

async def run(ids: list[int], limit: int = 4) -> dict[int, str]:
    if limit <= 0:
        raise ValueError("limit must be positive")

    lock = asyncio.Semaphore(limit)
    results: dict[int, str] = {}

    async def worker(i: int):
        async with lock:
            async with asyncio.timeout(1.0):
                results[i] = await fetch_one(i)

    async with asyncio.TaskGroup() as group:
        for i in ids:
            group.create_task(worker(i))

    return results

if __name__ == "__main__":
    print(asyncio.run(run(list(range(20)))))
```

TaskGroupが正常終了した時点で子タスクはすべて完了しています。Semaphoreは同時に最大4件のfetch_oneを許可します。timeoutはSemaphore取得後に始まるので、処理時間を制限し、取得待ち時間は含みません。

## 2. 失敗伝播とキャンセル

子タスクがCancelledError以外の例外を送出するとTaskGroupは他のタスクをキャンセルし、終了時にExceptionGroupとして伝播します。次の例で再現できます。

```python
async def fail():
    raise ValueError("invalid response")

async def test_failure():
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(fail())
            group.create_task(asyncio.sleep(100))
    except* ValueError as errors:
        print(len(errors.exceptions))
        
asyncio.run(test_failure())
```

各要求の成功・失敗を独立に扱うバッチなら、workerごとに想定される失敗を捕捉し記録します。すべての例外を握りつぶしたりCancelledErrorを抑制すると構造化並行処理の終了制御を壊す恐れがあります。

## 3. 同時実行数と毎秒要求数は別の概念

Semaphore(4)は同時に4件を許可しますが、要求が10msで終了すると毎秒数百件を開始できます。毎秒10件のAPIではトークンバケットなどの時間制限も必要です。

またこの実装は入力ごとにタスクを生成するので、数百万件ではメモリ負荷が大きくなります。asyncio.Queue(maxsize=...)と固定数のworkerで待機件数も制限します。

## 4. 実験と観察

- limitを1、4、16に変えて時間と同時実行数を比較する。
- fetchの開始・終了時に稼働カウンターを更新し、最大値がlimit以下になることを確認する。
- 一部の要求を1秒以上遅延させ、TimeoutErrorとキャンセルを確認する。
- 再試行では全体の時間予算と冪等性を検討する。

処理速度だけでなく、割当量、エラー率、待機時間、終了時にタスクが残っていないことを成功条件に含めます。

### 追加検証

キュー到着、取得、完了それぞれの時刻を計測します。API応答が速いのにworkerが過負荷になっている状況を判別できます。長いストリーム処理でタスクを無制限に作らないようにします。

## 参考資料

- [Python TaskGroupとキャンセル](https://docs.python.org/3/library/asyncio-task.html#task-groups)
- [Python Semaphore](https://docs.python.org/3/library/asyncio-sync.html#semaphore)
- [Python asyncio Queue](https://docs.python.org/3/library/asyncio-queue.html)
