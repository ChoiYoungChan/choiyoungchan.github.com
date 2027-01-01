---
layout: single
lang: ja
locale: ja-JP
title: "Python Generatorで大容量JSONLファイルをストリーミング処理する"
excerpt: "JSON Linesの逐次解析、不正行の分離、メモリ複雑度、tracemallocでの測定を実習します。"
description: "JSON Linesの逐次解析、不正行の分離、メモリ複雑度、tracemallocでの測定を実習します。"
permalink: /ja/python/python-streaming-jsonl-generator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:46:00 +0900
---

## 大容量ファイルをすべてメモリに置く必要はない

ログやデータセットをreadlines()で読みリストへ保存するとファイルサイズに応じてメモリが増加します。統計値や変換ファイルだけが必要なら一行ずつ読んですぐ処理します。

JSON Lines（JSONL）は一行に一つのJSON値がある形式です。各行を独立に解析でき、Generatorに適しています。通常のJSON配列を行単位に処理する方法は一般的には正しくありません。

## 1. 正常レコードとエラーを分けるGenerator

```python
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

def records(path: Path) -> Iterator[tuple[int, dict[str, Any] | None]]:
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, start=1):
            try:
                value = json.loads(line)
                if not isinstance(value, dict):
                    yield line_no, None
                else:
                    yield line_no, value
            except json.JSONDecodeError:
                yield line_no, None

def summarize(path: Path) -> tuple[int, int, int]:
    valid = invalid = total = 0
    for line_no, item in records(path):
        if item is None or type(item.get("amount")) is not int:
            invalid += 1
            print(f"invalid line: {line_no}")
            continue
        valid += 1
        total += item["amount"]
    return valid, invalid, total
```

yieldで関数実行が一時停止し、次の要求で再開します。レコードをリストに蓄積しないので一行ずつ処理できます。この例の金額は整数単位です。小数通貨にはDecimalか最小通貨単位の整数を使うとよいでしょう。

## 2. テスト入力を生成する

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    p = Path(tmp) / "data.jsonl"
    p.write_text(
        '{"amount": 10}\n'
        '{"amount": 20}\n'
        'not-json\n'
        '{"amount": true}\n'
        '[]\n',
        encoding="utf-8"
    )
    assert summarize(p) == (2, 3, 30)
```

Pythonではboolはintのサブクラスです。isinstance(amount, int)ではTrueも通過します。厳密な整数フィールド契約には型を直接比較する方法が適しています。

## 3. 複雑度の比較

入力の総バイト数をN、最長行をLとします。解析後のJSONオブジェクトの大きさが行長に比例するなら、ストリーミングの作業メモリはおおよそO(L)です。全レコードをリストに蓄積するとO(N)になります。どちらも通常は入力サイズに比例して読み込み、解析しますが、保存には追加の割り当てやGCコストが発生します。

一行自体が数GBならストリーミングでもその行は読み込む必要があります。必要なら最大レコードサイズを定義します。

## 4. メモリ測定

```python
import tracemalloc

tracemalloc.start()
summarize(Path("data.jsonl"))
_, peak = tracemalloc.get_traced_memory()
print(f"Python allocations peak: {peak / 1024**2:.2f} MiB")
tracemalloc.stop()
```

リストを使う実装と比較するときは入力、ログ出力、Pythonバージョン、実行環境を統一します。tracemallocは追跡対象のPython割り当てを測るのでプロセス全体のRSSとは異なります。

## 5. よくあるミス

- list(records(path))へ変換するとメモリ節約効果が失われる。
- Generatorは一度しか消費できない。必要なら再読込するか、一回目に複数の統計値を更新する。
- 途中で反復を止めるとファイルの解放が遅れることがある。明示的な解放にはcontextlib.closingを使う。
- 不良行を黙って無視せず、エラー件数と行番号を記録する。

全オブジェクトを保持する必要があるか最初に決め、不要であれば読込と変換を接続したストリーミング処理を選択します。

### 実践課題

フィールド欠落と不正JSONのカウンターを分け、長大な行のfixtureで最大サイズの方針を確認します。ベンチマーク中に大量のログを表示せず、別のエラー出力を用意します。メモリのピークを比較する前に両実装の統計値が一致することを確認しましょう。

## 参考資料

- [Python yield expressions](https://docs.python.org/3/reference/expressions.html#yield-expressions)
- [Python jsonモジュール](https://docs.python.org/3/library/json.html)
- [Python tracemalloc](https://docs.python.org/3/library/tracemalloc.html)
