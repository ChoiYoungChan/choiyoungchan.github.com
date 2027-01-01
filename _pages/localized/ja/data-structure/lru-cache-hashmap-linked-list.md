---
layout: single
lang: ja
locale: ja-JP
title: "LRUキャッシュ設計：ハッシュマップと双方向連結リスト"
excerpt: "LRUの削除規則、ヒット率、TTLとの違いを理解するPython実装。"
description: "LRUの削除規則、ヒット率、TTLとの違いを理解するPython実装。"
permalink: /ja/data-structure/lru-cache-hashmap-linked-list/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## キャッシュのどの項目を削除するか
キャッシュは同じデータの取得時間を削減しますが、メモリは有限です。LRU（Least Recently Used）は最後のアクセスが最も古い項目を削除します。最近アクセスした項目がまた利用されるという時間的局所性がある場合に有効です。配列で順序を保つと移動コストが高く、ハッシュマップと双方向連結リストなら平均O(1)で処理できます。

## 1. 不変条件
マップの各キーはリスト内に一つだけ存在します。左端は最古、右端は最新です。get成功・put更新で右端へ移動し、容量超過時に左端を削除します。PythonのOrderedDictでこの動作を確認できます。
```python
from collections import OrderedDict

class LRU:
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("positive capacity required")
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            raise KeyError(key)
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)

cache = LRU(2)
cache.put("a", 1)
cache.put("b", 2)
assert cache.get("a") == 1
cache.put("c", 3)
assert list(cache.data) == ["a", "c"]
assert "b" not in cache.data

cache.put("a", 10)
assert list(cache.data) == ["c", "a"]
assert cache.get("a") == 10
```
手動実装ではprevとnextを各ノードに保持し、マップで得たノードを切り離して末尾へ挿入します。ダミーのsentinelを両端に置けば空リストや端点の条件分岐を削減できます。

## 2. 計算量
ハッシュ検索と順序変更は平均O(1)なのでgetとputも平均O(1)です。衝突を含めると最悪計算量まで定数とは限りません。ノードの空間はO(capacity)で、値のサイズは別途考慮します。1件が数KBでも数百MBでも同じ1件として数えるため、件数上限は実メモリ上限とは異なります。

## 3. LRUが不向きなケース
容量100のキャッシュで101種類のキーを順に繰り返すと次に必要な項目が排除され続け、ヒット率が低下します。一度しか使わない大量データも頻出項目を追い出します。LFUや投入ポリシーを検討します。TTL（有効期間）は別の仕組みです。古い値でも頻繁にアクセスすればLRUで削除されないため、鮮度には期限や変更時の無効化が必要です。

## 4. テストと運用
容量1、既存キー更新、不在キー、Noneの保存を検証します。Noneが保存された場合とミスを区別するsentinelや例外を使います。getも順序を変更するので、putと同様にロックまたは検証済みの並行キャッシュを使います。同一キーへの同時ミスは処理をまとめてキャッシュスタンピードを防ぎます。ヒット率、保持バイト数、削除数、取得遅延を実測します。

## 参考資料

- [Python collections.OrderedDict](https://docs.python.org/3/library/collections.html#collections.OrderedDict)
- [Python functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache)
