---
layout: single
lang: ja
locale: ja-JP
title: "Python cProfileによる性能ボトルネックの発見：tottimeとcumtimeの違い"
excerpt: "呼び出し回数と計測時間を理解し、timeitで最適化前後を検証します。"
description: "呼び出し回数と計測時間を理解し、timeitで最適化前後を検証します。"
permalink: /ja/python/python-cprofile-tottime-cumtime/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:06:15 +0900
last_modified_at: 2027-01-01 22:53:00 +0900
---

## 遅いコードの原因を推測するより測定する

遅く見える関数でも、実際は下位関数、繰り返されるI/O、呼び出し回数がボトルネックかもしれません。cProfileは関数呼び出しの統計を収集し、pstatsは結果を並べ替えて確認できます。

## 1. 再現可能な性能問題を作る

商品リストのSKUを繰り返し検索するコードです。

```python
# profile_demo.py
import cProfile
import pstats

def find(items, sku):
    for key, price in items:
        if key == sku:
            return price
    raise KeyError(sku)

def report(items, orders):
    return sum(find(items, sku) for sku in orders)

items = [(i, 1 + i % 10) for i in range(3000)]
orders = list(range(3000))

profiler = cProfile.Profile()
profiler.enable()
answer = report(items, orders)
profiler.disable()

pstats.Stats(profiler).sort_stats("cumulative").print_stats(10)
```

findは一回の検索で最悪O(n)、注文数m回繰り返すので全体はO(nm)です。

## 2. 結果の列を解釈する

| 項目 | 意味 |
|---|---|
| ncalls | 呼び出し回数（再帰ではprimitive呼び出しを区別） |
| tottime | 下位関数を除いた関数自身の時間 |
| cumtime | 関数と下位呼び出しの累積時間 |
| percall | 対応する時間を関連呼び出し数で割った値 |

最上位reportの累積時間が大きくてもreport自身の演算が遅いとは限りません。呼び出し関係を調べ、findのように呼び出し数と内部時間が大きい箇所を分析します。

## 3. 最適化後の性能と正しさを検証

```python
def report_indexed(items, orders):
    index = dict(items)
    return sum(index[sku] for sku in orders)

assert report(items, orders) == report_indexed(items, orders)

import timeit
old = timeit.repeat(lambda: report(items, orders), number=1, repeat=5)
new = timeit.repeat(lambda: report_indexed(items, orders), number=1, repeat=5)
print("old minimum:", min(old))
print("new minimum:", min(new))
```

ハッシュマップを構築して繰り返し検索すれば平均O(n+m)の時間になります。追加メモリはO(n)です。実データでSKUが重複する場合、findは最初の値、dictは最後の値を選ぶため、キーの一意性を検証してから変更します。

例は重複なしの入力で比較します。実行時間はハードウェアやPython実装によって異なるので特定の数値を保証しません。

## 4. 実際の業務で計測する

cProfileには計測オーバーヘッドがあります。ボトルネック候補を見つけ、最終速度比較はプロファイラを止めて行います。CPU計算、ディスク、外部API、DB待ち時間は原因が異なり、DB要求数や通信遅延も別に測定します。

小さな入力、平均的な入力、大きな入力を同条件で再現します。最適化は正答が変わっていないことの検証とセットで意味があります。

### 練習

キーの一意性を保って入力を増やし、絶対時間一つではなく増加傾向を比較します。重複SKUの入力も追加して意味の違いを確かめます。実行時間とともにインデックスのメモリ負荷も記録します。

## 参考資料

- [Python Profilers](https://docs.python.org/3/library/profile.html)
- [Python timeit](https://docs.python.org/3/library/timeit.html)
