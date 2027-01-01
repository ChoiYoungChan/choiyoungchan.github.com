---
layout: single
lang: ja
locale: ja-JP
title: "Binary Liftingで最小共通祖先（LCA）クエリを高速化する"
excerpt: "祖先テーブル、深さ合わせ、正しさの根拠、Python実装と時間・メモリの比較を解説する。"
description: "祖先テーブル、深さ合わせ、正しさの根拠、Python実装と時間・メモリの比較を解説する。"
permalink: /ja/algorithm/binary-lifting-lowest-common-ancestor/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 13:08:24 +0900
last_modified_at: 2027-01-01 13:08:24 +0900
---

## 組織図の二つのノードに共通する上司を繰り返し求めるなら？

根付き木のLCA（Lowest Common Ancestor）は二つのノードに共通する祖先のうち最も深いノードである。ディレクトリ階層、組織構造、木上の経路長計算などに利用できる。

親を一段ずつたどる方法は単純だが、一直線の木では一回のクエリに最悪O(n)かかる。木が固定されクエリが多いなら、前処理を行って各クエリをO(log n)に削減する方法が有効である。

## 1. 2のべき乗の距離にある祖先を保持する

up[j][v]をvから2^j辺上にある祖先と定義し、根の親は根自身とする。

```text
up[0][v] = parent[v]
up[j][v] = up[j-1][ up[j-1][v] ]
```

深さ13のノードを深さ0へ移動させるときは13=8+4+1を用いる。13回の移動の代わりに三回のテーブル参照で済む。最大深さはn-1なのでn.bit_length()行で可能な深さの差を表現できる。

## 2. 二段階のクエリと不変条件

最初に深いノードをもう一方と同じ深さに移動する。二つが一致すればそのノードがLCAである。一致しない場合は大きなジャンプから順に調べ、候補となる祖先が異なる場合だけ両方を移動する。

同じ深さの二つのノードから同じ距離を上がった祖先が異なるなら、まだ共通祖先より下にいる。候補が同じ場合は目的の位置を越える可能性があるのでそのジャンプを見送る。全ジャンプを処理すると異なる二ノードは同じ親を持ち、その親が最も深い共通祖先となる。

## 3. Python実装と境界ケース

```python
from collections import deque

class LCA:
    def __init__(self, n, edges, root=0):
        if n <= 0 or not 0 <= root < n or len(edges) != n - 1:
            raise ValueError("expected a nonempty tree")
        adj = [[] for _ in range(n)]
        for u, v in edges:
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError("invalid vertex")
            adj[u].append(v)
            adj[v].append(u)

        self.depth = [-1] * n
        parent = [root] * n
        self.depth[root] = 0
        q = deque([root])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if self.depth[v] == -1:
                    parent[v] = u
                    self.depth[v] = self.depth[u] + 1
                    q.append(v)
        if -1 in self.depth:
            raise ValueError("tree must be connected")

        self.up = [parent]
        for _ in range(1, n.bit_length()):
            prev = self.up[-1]
            self.up.append([prev[prev[v]] for v in range(n)])

    def query(self, a, b):
        n = len(self.depth)
        if not (0 <= a < n and 0 <= b < n):
            raise ValueError("invalid vertex")
        if self.depth[a] < self.depth[b]:
            a, b = b, a
        diff = self.depth[a] - self.depth[b]
        for j, row in enumerate(self.up):
            if diff & (1 << j):
                a = row[a]
        if a == b:
            return a
        for row in reversed(self.up):
            if row[a] != row[b]:
                a, b = row[a], row[b]
        return self.up[0][a]

tree = LCA(7, [(0,1),(0,2),(1,3),(1,4),(2,5),(5,6)])
assert tree.query(3, 4) == 1
assert tree.query(3, 6) == 0
assert tree.query(5, 6) == 5
assert tree.query(2, 2) == 2
print("all tests passed")
```

BFSで親と深さを構築する。辺の数がn-1であり連結であることから無向木の条件を確認する。再帰DFSではないので長い一本道でもPythonの再帰制限に達しない。同一ノード、親子、根のみを共有するノード、兄弟ノードをテストする。

## 4. コスト比較と適用基準

| 方法 | 前処理 | クエリ最悪 | メモリ |
|---|---:|---:|---:|
| 親を順にたどる | O(n) | O(n) | O(n) |
| Binary Lifting | O(n log n) | O(log n) | O(n log n) |

n=100,000では17行が必要となる。32ビット整数の詰め込み配列ならテーブルだけで約6.8MBだが、Pythonのリストにはオブジェクトと参照の追加コストがかかる。メモリ制約が強い場合は配列型や言語の変更、クエリ数に応じた別手法を検討する。

重みのない辺の距離はd(a)+d(b)-2d(LCA(a,b))で計算できる。例の3と6の深さは2と3で、LCAである根の深さは0なので距離は5である。

## 5. 実運用の失敗条件と検証

テーブルは固定された根付き木を仮定する。辺の追加・削除や根の変更後に古いテーブルを使うと誤った結果が出る可能性がある。DAGや一般グラフには同じ定義をそのまま適用できない。動的な構造では更新コストと別のデータ構造を検討する。

公開前に小さなランダム木を複数作り、全ノード対で単純な親ポインタの手法と結果を比較する。次に一本道、星型、平衡木で前処理時間、クエリの中央値、メモリ使用量を個別に測る。前処理コストが節約される総クエリ時間を上回るなら単純な方法の方が経済的である。

## 参考資料

- [Carnegie Mellon University: LCA tutorial](https://www.contest.cs.cmu.edu/295/s20/tutorials/lca.mark)
- [関連する記事：区間スケジューリング](/ja/algorithm/interval-scheduling-earliest-finish/)
