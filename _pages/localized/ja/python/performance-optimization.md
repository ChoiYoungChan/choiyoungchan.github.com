---
layout: single
lang: ja
locale: ja-JP
title: "Python性能最適化：アルゴリズム、ループ、メモリ、プロファイリング"
excerpt: "構造とアルゴリズムの選択、ジェネレータ、再現可能な性能計測を学びます。"
description: "構造とアルゴリズムの選択、ジェネレータ、再現可能な性能計測を学びます。"
permalink: /ja/python/performance-optimization/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## 測定したボトルネックを改善する

性能最適化は実行時間や資源使用を減らし、サーバーコストや応答遅延の改善につながります。無計画に書き換えるのでなく代表的負荷と正しさの基準を用意します。

## 1. アルゴリズムとデータ構造

時間・空間計算量を検討します。長いlistの所属判定を繰り返すと各O(n)ですが、setやdictは構築コストとメモリを使って平均O(1)の検索を提供します。

## 2. 繰り返し処理を減らす

```python
# 明示的なループ
result = []
for i in range(1000000):
    result.append(i * 2)

# 別の実装
result = [i * 2 for i in range(1000000)]
```

内包表記はCPythonで明示的なappendループよりバイトコードのオーバーヘッドが少ないことがあります。timeitで測定し、常に速いとは決めつけません。

関数呼び出しにはコストがありますがlambdaにしてもそのコストは消えません。繰り返される不変の計算を減らし、不必要なインライン化より明確な名前付き関数を選びます。

## 3. 組み込み機能とライブラリ

sum、map、filterや必要に応じてfunctools.reduceを使います。NumPy・pandasはコンパイルされたコードによるベクトル化を利用できますが、小さい入力やデータ変換のコストが支配的な場合もあります。

## 4. メモリ

```python
# 明示的なループ
result = [i * 2 for i in range(1000000)]

# 別の実装
result = (i * 2 for i in range(1000000))  # ジェネレータ式
```

listは全結果を生成しますがGeneratorは消費時に値を作ります。生成時間だけの比較は誤解を招きます。sum(...)などで同じ処理量を消費して比較します。ファイルは一行ずつ反復し、必要ならメモリマッピングも検討します。

## 5. プロファイリング

cProfileで呼び出し統計、line_profilerで行別時間、memory_profilerでメモリを測ります。計測のオーバーヘッドに注意します。

### cProfile

```python
import cProfile

def my_function():
    # 計測対象のコード
    return sum(i * 2 for i in range(100_000))

cProfile.run('my_function()')
```

### line_profiler

python -m pip install line_profilerで導入し、line_demo.pyとして保存しkernprof -l -v line_demo.pyで実行します。

```python
@profile
def my_function():
    # 計測対象のコード
    return sum(i * 2 for i in range(100_000))

my_function()
```

### memory_profiler

python -m pip install memory_profilerで導入し、memory_demo.pyとして保存しpython -m memory_profiler memory_demo.pyで実行します。

```python
@profile
def my_function():
    # メモリ計測対象のコード
    return [i * 2 for i in range(100_000)]

my_function()
```

## 6. 実務の合格条件

同一入力・出力要件で複数回の実行とピークメモリを測定します。結果が一致すること、スループットや遅延分布、トレードオフを確認します。最適化で不具合を導入しないようにします。

## 参考資料

- [Python profiling](https://docs.python.org/3/library/profile.html)
- [Python timeit](https://docs.python.org/3/library/timeit.html)
