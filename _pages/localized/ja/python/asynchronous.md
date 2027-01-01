---
layout: single
lang: ja
locale: ja-JP
title: "Python非同期プログラミング：asyncio、コルーチン、非ブロッキングI/O"
excerpt: "asyncio、コルーチン、Future、並行処理、HTTP・ファイルの非同期処理を学びます。"
description: "asyncio、コルーチン、Future、並行処理、HTTP・ファイルの非同期処理を学びます。"
permalink: /ja/python/asynchronous/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## 非同期処理を利用する理由

非同期プログラムはI/O待ち中に他のタスクを進められます。通信が多い処理に適しますが、CPU負荷の高い計算が自動的に速くなるわけではありません。協調スケジューリングにはawaitで制御を譲る必要があります。

## 1. asyncioの基礎

イベントループはタスクとコールバックをスケジュールします。

```python
import asyncio

async def main():
    print("Hello, Async!")

asyncio.run(main())
```

async def関数を呼ぶとコルーチンを生成します。awaitするかタスクとしてスケジュールして実行します。

```python
import asyncio

async def fetch_data():
    print("Fetching data...")
    await asyncio.sleep(1)  # 1秒待つ
    print("Data fetched!")
    return "Data"

async def main():
    data = await fetch_data()
    print(data)

asyncio.run(main())
```

Futureは将来の結果を表し、TaskはコルーチンをスケジュールするFuture相当のオブジェクトです。コルーチンを直接awaitすると現在のタスクで実行します。

## 2. 非同期関数の定義と呼び出し

```python
async def my_async_function():
    # 非同期処理を行う
    await asyncio.sleep(1)
    return "Result"
```

```python
async def main():
    result = await my_async_function()
    print(result)

asyncio.run(main())
```

import asyncioと合わせて実行します。awaitするだけでは二つの呼び出しを並行実行しません。比較例：

```python
async def parallel():
    return await asyncio.gather(my_async_function(), my_async_function())
```

二つのsleepを順次実行するのではなく、待ち時間を重ねます。

## 3. aiohttpによるHTTP

python -m pip install aiohttpで導入します。

```python
import asyncio
import aiohttp

async def fetch_url(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
            response.raise_for_status()
            return await response.text()

async def main():
    url = "https://www.example.com"
    data = await fetch_url(url)
    print(data[:100])  # 最初の100文字を出力

asyncio.run(main())
```

多数の要求ではClientSessionを再利用し、同時実行数を制限します。タイムアウト、接続、HTTPエラーを明示的に処理します。

## 4. aiofilesによるファイルI/O

python -m pip install aiofilesで導入します。

```python
import asyncio
import aiofiles

async def read_file(filename):
    async with aiofiles.open(filename, mode='r', encoding='utf-8') as f:
        contents = await f.read()
        return contents

async def main():
    contents = await read_file("my_file.txt")
    print(contents[:100])  # 最初の100文字を出力

asyncio.run(main())
```

事前にmy_file.txtを作成します。aiofilesはブロッキングI/Oにスレッドプールを使います。通常のファイルAPIがasync defの中にあるだけで非ブロッキングにはなりません。

## 5. まとめと検証

time.perf_counter()で順次実行とgatherの時間を比較し、失敗伝播やキャンセルを調べます。コルーチン内のtime.sleep()などブロッキング操作は避け、ブロッキングI/OやCPU負荷に応じてスレッド・プロセス実行を選びます。

## 参考資料

- [Python asyncio](https://docs.python.org/3/library/asyncio.html)
- [aiohttp client quickstart](https://docs.aiohttp.org/en/stable/client_quickstart.html)
