---
layout: single
lang: ja
locale: ja-JP
title: "優先度が変わるタスクキュー：ヒープの遅延無効化とメモリ管理"
excerpt: "heapq と一意なトークンで優先度変更・取消・再登録を扱い、古い要素の蓄積を抑えます."
description: "heapq と一意なトークンで優先度変更・取消・再登録を扱い、古い要素の蓄積を抑えます."
permalink: /ja/data-structure/heap-lazy-invalidation-priority-updates/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 14:03:55 +0900
last_modified_at: 2027-01-01 14:03:55 +0900
---

## 単純な優先度キューだけでは足りない理由

10万件のバッチ処理が待機しており、顧客の要望によって緊急度が変わる状況を想像してください。変更ごとに全件をソートすると O(n log n) が必要です。ヒープ内部から対象を直接検索して書き換える場合も、探索とヒープ条件の復元が必要になります。

古い要素の位置を探す代わりに、新しい優先度を挿入し、古い要素が取り出される際に無効と判断する方法が遅延無効化です。

## 1. 現在の状態とヒープを分離する

最小ヒープの根は最小優先度を持ちますが、タスク A の要素が現在も有効かはヒープだけでは分かりません。

- live: タスク ID と現在の優先度・一意トークンの対応表。
- heap: 優先度、トークン、ID の組。
- 更新では新しいトークンを発行し、live を置き換えて挿入する。
- 取消では live から ID を削除する。古いヒープ要素は無効になる。

単調増加トークンは同順位の比較にも使えるため、タスクそのものを比較しなくて済みます。同じ ID と優先度で再登録した場合も古い要素が復活する ABA 問題を防げます。

## 2. 実行例：更新・取消・再登録

数値が小さいほど先に実行します。Python 標準ライブラリのみを使用し、単一スレッドを前提とします。並行更新にはロックまたは単一コンシューマー構成が必要です。

~~~python
import heapq
from itertools import count

class TaskQueue:
    def __init__(self):
        self.heap = []
        self.live = {}
        self.seq = count()

    def put(self, task, priority):
        token = next(self.seq)
        self.live[task] = (priority, token)
        heapq.heappush(self.heap, (priority, token, task))
        self._compact()

    def cancel(self, task):
        self.live.pop(task, None)
        self._compact()

    def pop(self):
        while self.heap:
            p, token, task = heapq.heappop(self.heap)
            if self.live.get(task) == (p, token):
                del self.live[task]
                self._compact()
                return task, p
        raise IndexError("empty queue")

    def _compact(self):
        if len(self.heap) > 2 * len(self.live) + 64:
            self.heap = [(p, t, k)
                         for k, (p, t) in self.live.items()]
            heapq.heapify(self.heap)

q = TaskQueue()
q.put("A", 1)
q.put("B", 3)
q.put("A", 5)  # supersedes A at priority 1
q.put("C", 2)
q.cancel("C")
assert q.pop() == ("B", 3)
assert q.pop() == ("A", 5)
q.put("X", 5)
q.cancel("X")
q.put("X", 5)
assert q.pop() == ("X", 5)
try:
    q.pop()
except IndexError:
    print("B -> A; recreated X; empty")
else:
    raise AssertionError("stale entry returned")
~~~

期待される出力は B -> A; recreated X; empty です。A の優先度は1から5に変更され、優先度2の C は取り消されました。古い A と C が物理ヒープから先に取り出されても、実行対象としては返りません。

## 3. 計算量は物理ヒープの大きさで決まる

有効タスク数を N、物理ヒープ要素数を H とします。更新の基本コストは O(log H)、辞書検索は平均 O(1) です。有効な要素の前に古い要素を k 個捨てる pop は O((k+1) log H) まで増えます。

古い要素は最大一度しか除去されないため長期的な処理量は良好でも、個々の pop の短い遅延は保証されません。取り出さずに更新を繰り返すとメモリも H に比例して増加します。

例では H > 2N + 64 で live のみから再構成します。heapify は線形時間です。古い項目が十分貯まってから実行するため、変更ごとの全探索よりコストを分散できます。64 は例の余裕であり普遍的な最適値ではありません。

## 4. 代替案を比較する

| 方式 | 長所 | 短所 |
| --- | --- | --- |
| 毎回ソート | 実装と確認が容易 | 頻繁な更新が高コスト |
| 遅延無効化ヒープ | 標準ライブラリで実装 | 古い要素と瞬間的遅延の管理 |
| インデックス付きヒープ | 位置を追跡し O(log N) で更新 | 位置マップの保守が複雑 |
| DB キュー | 適切な永続化でプロセス終了後も保持 | ネットワーク・取引コスト |

厳密なリアルタイム期限なら最悪遅延を考慮します。小規模で更新が少なければソート済みリストでも十分です。上記のメモリキューだけでは複数ワーカー間の永続化や障害復旧を保証しません。

## 5. 性能の検証

固定シードで挿入・更新・取消を10万回生成し、live の最小値を順次探索する参照実装と pop の結果を照合します。同順位はトークン順も確認してください。更新割合を10%、50%、90%に変え、総実行時間、pop の p95/p99、最大 H/N、メモリを別々に記録します。

多数の更新後に一括 pop、全件取消、ID 再利用、同順位を重点的にテストします。平均遅延だけでは再構成時の遅延を見逃します。運用では有効件数、物理ヒープ長、再構成回数を個別に観測してください。

## 参考資料

- [Python heapq documentation](https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes)

