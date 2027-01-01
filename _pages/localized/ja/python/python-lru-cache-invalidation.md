---
layout: single
lang: ja
locale: ja-JP
title: "Python functools.lru_cache入門：繰り返し計算の削減とキャッシュの無効化"
excerpt: "PythonのLRUキャッシュの容量、cache_info、無効化、マルチスレッドでの注意点を解説します。"
description: "PythonのLRUキャッシュの容量、cache_info、無効化、マルチスレッドでの注意点を解説します。"
permalink: /ja/python/python-lru-cache-invalidation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "目次"
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01 10:46:41 +0900
---

## 同じ計算が何度も実行される場合

商品コードの分析など、同じ入力から同じ出力を返す純粋関数では再計算を減らせます。ただし、データベースやファイル内の値が変化する関数を無条件にキャッシュすると、古い結果を返す可能性があります。

## 1. 小さなキャッシュの動作を確認する

```python
from functools import lru_cache

@lru_cache(maxsize=2)
def tax(price: int, rate: int) -> int:
    return price * rate // 100

assert tax(1000, 10) == 100
assert tax(1000, 10) == 100
tax(2000, 10)
tax(3000, 10)
info = tax.cache_info()
assert (info.hits, info.misses, info.currsize) == (1, 3, 2)
tax(1000, 10)  # 最も古い項目は削除済みなのでミス
assert tax.cache_info().misses == 4
tax.cache_clear()
assert tax.cache_info().currsize == 0
```

追加パッケージなしでPython 3から実行できます。最大2項目を保持し、容量が不足すると最後に使用した時点が最も古い項目を削除します。

## 2. 結果を変える条件もキャッシュキーに含める

税率表のバージョンなど結果に影響する外部設定があれば、バージョンをキーに含めるか、設定更新時にcache_clear()を呼び出します。引数はハッシュ可能でなければならず、変更可能なlistをそのまま渡すことはできません。

サーバーでは容量制限も重要です。maxsize=Noneは無制限のキャッシュなので、リクエストのキーが増え続けるサービスではメモリ使用量が増大する可能性があります。

## 3. キャッシュが適さないケース

- 現在時刻や乱数を返す関数：毎回独立した結果が必要です。
- ユーザーごとに権限が異なる結果：キーが不適切だと他のユーザーのデータを返す危険があります。
- async関数：コルーチンオブジェクトを保存することと、実行完了後の結果を保存することは異なります。
- 複数プロセス：lru_cacheは各プロセス内で動作し、共有キャッシュではありません。

キャッシュ自体はスレッドセーフですが、同じキーへの初回呼び出しが同時に発生すると計算が複数回実行される場合があります。決済や外部への変更処理の冪等性を保証する仕組みとしては使用しないでください。

## 参考資料

- [Python公式ドキュメント：functools.lru_cache](https://docs.python.org/ja/3/library/functools.html#functools.lru_cache)
- [LRUのデータ構造（韓国語）](/data-structure/lru-cache-hashmap-linked-list/)

