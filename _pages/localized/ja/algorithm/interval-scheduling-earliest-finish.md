---
layout: single
lang: ja
locale: ja-JP
title: "Interval Scheduling：終了時刻が早い仕事を選ぶ貪欲法"
excerpt: "重ならない仕事の最大個数を終了時刻で解き、交換論法と重み付きの場合の反例を解説します。"
description: "重ならない仕事の最大個数を終了時刻で解き、交換論法と重み付きの場合の反例を解説します。"
permalink: /ja/algorithm/interval-scheduling-earliest-finish/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:09:07 +0900
last_modified_at: 2027-01-01 11:32:34 +0900
---

## 会議室一つに最大何件の予約を入れられるか？

会議ごとに開始時刻と終了時刻が決まり、一つの部屋で重ならない会議の最大個数を選びます。開始時刻が早い順や時間が短い順が常に最適とは限りません。区間を半開区間[start,end)で表すと、前の終了時刻に次を開始できます。すべての仕事の価値が同じなら終了時刻の早い順に選ぶと最適解になります。

## 1. Python実装

```python
def schedule(intervals):
    if any(start >= end for start, end in intervals):
        raise ValueError("positive interval duration required")

    chosen = []
    last_end = None
    for start, end in sorted(intervals, key=lambda x: (x[1], x[0])):
        if last_end is None or start >= last_end:
            chosen.append((start, end))
            last_end = end
    return chosen

jobs = [(1, 4), (2, 3), (3, 5), (5, 7), (4, 8)]
result = schedule(jobs)
assert result == [(2, 3), (3, 5), (5, 7)]
```

ソートはO(n log n)、一度の走査はO(n)、合計O(n log n)です。終了時刻順に整列済みなら走査だけで済みます。sortedは新しいリストを作り、結果の保存にも領域が必要です。この例の入力は再走査できる区間リストを想定します。

## 2. 交換論法

最も早く終わる区間をg、ある最適解の先頭区間をoとします。gの終了時刻はoより遅くありません。最適解でoをgに置き換えても後続区間と重ならず、選択数は変わりません。つまりgから始まる最適解が少なくとも一つあります。gの後に選べる残りの区間について同じ議論を繰り返せば貪欲法が最適です。

## 3. 重みが異なる場合の反例

| 仕事 | 区間 | 利益 |
|---|---|---:|
| A | [0,2) | 1 |
| B | [2,4) | 1 |
| C | [0,4) | 10 |

個数最大化ではAとBを選ぶのが最適です。利益最大化ではCの利益10が大きくなります。重み付き区間スケジューリングは終了時刻順に整列後、動的計画法を利用できます。

## 4. ランダムな入力による検証

区間数が少ない場合は全部分集合を調べ最大数を求め、貪欲法の結果と比較します。開始または終了時刻が同じ区間、完全に含まれる区間、端点が接する区間を含めます。

実際には準備時間、交代勤務、複数資源、優先順位などがあります。モデルの制約が違えば貪欲法がそのまま最適とは限りません。

## 参考資料

- [MIT OCW 6.046J Design and Analysis of Algorithms](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/)
- [Python sorted](https://docs.python.org/ja/3/library/functions.html#sorted)
