---
layout: single
lang: ja
locale: ja-JP
title: "並列・分散処理：共有メモリ、MPI、Python multiprocessing"
excerpt: "タスク分割、プロセス同期、通信オーバーヘッドとPythonのローカル・分散実装を解説します。"
description: "タスク分割、プロセス同期、通信オーバーヘッドとPythonのローカル・分散実装を解説します。"
permalink: /ja/ai/parallel-distributed-processing/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 並列処理と分散処理

並列処理は仕事の複数部分を同時に実行し、分散処理は独立ノードが通信して協調する方法です。HPC、大規模データ処理、AI学習などで活用されます。PDP（Parallel Distributed Processing）は歴史的には図にあるニューラルネットワークのコネクショニズムモデルも指し、プロセスやクラスタプログラミングとは異なる用法です。

![歴史的なPDPコネクショニズムモデル](https://github.com/user-attachments/assets/bac5f1a9-533e-4667-81d1-9ba4d0b0b2e8)

画像出典：[PDP model from Adams (1990)](https://www.researchgate.net/figure/Parallel-distributed-processing-pdp-model-from-Adams-1990-158_fig1_286760498)。

## 共有メモリと分散メモリ

共有メモリのworkerは同じデータ領域を参照でき、分散メモリのworkerは独立した領域を持ちメッセージで情報を交換します。処理高速化や一台で扱えないデータへの拡張が利点ですが、協調の複雑性、通信費用、負荷分散が課題です。

Amdahlの法則では固定作業の直列割合をs、worker数をNとすると理想高速化は最大1/(s+(1-s)/N)です。オーバーヘッドもあるので4workerで必ず4倍になるわけではありません。

## タスク分割とローカルプロセス

1. 独立した小さな仕事へ分割。
2. workerに仕事を配分し負荷を均等化。
3. 共有状態へのアクセスに注意しながら並列処理。
4. 結果を統合し正しさを検証。

```python
import multiprocessing as mp

def worker(n):
    return n, sum(i*i for i in range(n))

if __name__ == "__main__":
    values = [50000, 100000, 150000, 200000]
    with mp.Pool(4) as pool:
        results = pool.map(worker, values)
    print(results)
    assert results == [worker(n) for n in values]
```

Pythonスクリプトとして実行します。main guardはspawn方式の環境でプロセス生成の再帰を避けます。assertは直列計算との一致を確認します。十分な規模の仕事で実行時間を測り、生成・通信の費用に見合うか比較します。

## MPIによる分散処理の例

```python
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank, size = comm.Get_rank(), comm.Get_size()
chunks = None
if rank == 0:
    data = [1,2,3,4,5]
    chunks = [data[i::size] for i in range(size)]
local = comm.scatter(chunks, root=0)
total = comm.reduce(sum(local), op=MPI.SUM, root=0)
if rank == 0:
    assert total == 15
    print("Sum:", total)
```

mpi4pyと対応するMPIランタイムを用意し、sum_mpi.pyとして保存して実行します。

```bash
mpiexec -n 4 python sum_mpi.py
```

scatterで各プロセスへデータを配り、reduceで合計を集約します。rank数に関係なくrootは15を表示します。一台でも分散メモリ型の処理を学べますが、複数ノードのクラスタには別途MPI設定が必要です。

## 実装上の注意

仕事量に応じて分割し、演算量に対する通信量を測定し、本当に必要な箇所でのみ同期します。AI学習ではデータ並列が勾配を交換し、モデル並列はパラメータや演算を分割します。ネットワーク帯域や同期で拡張性が制限されるため、直列基準と処理量、worker稼働率、メモリ、計算結果を比較します。

## 参考資料

- [Python multiprocessing](https://docs.python.org/3/library/multiprocessing.html)
- [mpi4py tutorial](https://mpi4py.readthedocs.io/en/stable/tutorial.html)
