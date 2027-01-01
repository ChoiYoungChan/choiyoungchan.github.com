---
layout: single
lang: ja
locale: ja-JP
title: "スライディングウィンドウによる最短部分配列：O(n) の二ポインタ法が成立する条件"
excerpt: "非負数の部分配列和を最適化し、負数がある場合の反例を分析します。"
description: "非負数の部分配列和を最適化し、負数がある場合の反例を分析します。"
permalink: /ja/algorithm/sliding-window-minimum-subarray/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## すべての連続区間を調べるとどの程度の費用がかかるか

長さ n の配列で合計が target 以上となる最短連続部分配列を求めます。始点・終点の候補は O(n²) 個あります。すべての要素が非負ならスライディングウィンドウで O(n) の時間で解けます。

## 1. 範囲を広げ、条件を満たす限り縮める

右ポインタを進め要素を加算します。合計が target 以上の間に長さを記録し、左端要素を減算して左ポインタを進めます。

```python
def min_subarray(target: int, nums: list[int]) -> int:
    if target <= 0 or any(x < 0 for x in nums):
        raise ValueError("positive target and nonnegative values required")

    left = 0
    total = 0
    best = len(nums) + 1

    for right, value in enumerate(nums):
        total += value
        while total >= target:
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1

    return 0 if best > len(nums) else best

assert min_subarray(7, [2, 3, 1, 2, 4, 3]) == 2
assert min_subarray(5, [0, 1, 1]) == 0
assert min_subarray(1, [0, 1, 0]) == 1
```

while が for にネストしていても両ポインタは前向きにしか進みません。各要素はウィンドウに最大一回入り、最大一回取り除かれます。全時間 O(n)、入力以外の追加空間 O(1) です。

## 2. 負数があるとなぜ成立しないか

[1, −1, 5]、target=5 を考えます。右端までの合計は 5 ですが、先頭要素を除くと 4 になるため縮小が止まります。続けて −1 を除けば最適な長さ 1 の [5] を得られます。左端を除くと和が増えないという前提が崩れています。

符号付きの一般問題には累積和と単調 deque など別のアルゴリズムが必要です。単純なスライディングウィンドウに場当たり的な例外条件を加えても一般解にはなりません。

## 3. 素朴実装とランダムテスト

```python
import random

def slow(target, a):
    best = len(a) + 1
    for i in range(len(a)):
        total = 0
        for j in range(i, len(a)):
            total += a[j]
            if total >= target:
                best = min(best, j - i + 1)
    return 0 if best > len(a) else best

rng = random.Random(42)
for _ in range(1000):
    a = [rng.randrange(6) for _ in range(rng.randrange(20))]
    target = rng.randrange(1, 30)
    assert min_subarray(target, a) == slow(target, a)
```

前節の関数と一緒に実行します。シード固定のランダムデータで全区間列挙の結果と最適化版を比較し、境界の誤りを検出します。性能比較は複数サイズの同じ入力で別途行いましょう。

## 4. 実務応用と条件

イベント量の累積が閾値に達する最短連続期間などに応用できます。ただし返金・取引取消のような負の値を扱う場合は単調性が維持されるかを確認します。アルゴリズムの名称より入力条件と不変条件が重要です。

## 参考資料

- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [Python timeit documentation](https://docs.python.org/3/library/timeit.html)
