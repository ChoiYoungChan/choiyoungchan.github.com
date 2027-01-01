---
layout: single
lang: ja
locale: ja-JP
title: "Bloom Filter：省メモリの存在判定と偽陽性確率"
excerpt: "ビット配列とハッシュ関数、偽陽性確率の近似、最適なハッシュ数をPythonで検証する。"
description: "ビット配列とハッシュ関数、偽陽性確率の近似、最適なハッシュ数をPythonで検証する。"
permalink: /ja/data-structure/bloom-filter-false-positive/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:44:13 +0900
last_modified_at: 2027-01-01 12:00:10 +0900
---

## 登録済みのキーを確認するためにすべての値を保存する必要があるのか？

数百万件のキーを持つストレージの前段で高速な存在判定を行うにはBloom Filterが便利である。値全体を保持せず、固定長のビット配列上で複数のハッシュ位置を1にする。

通常の挿入専用Bloom Filterは登録済み項目に偽陰性を発生させない。ただし陽性結果は偽陽性の可能性があるため、正確な照合には別のストレージが必要になる。

## 1. 偽陽性確率の近似

m個のビット、各項目につきk個の一様かつ独立なハッシュ位置、n個の挿入項目を仮定する。

```text
P(bit = 0) = (1 - 1/m)^(kn) ≈ exp(-kn/m)
P(false positive) ≈ (1 - exp(-kn/m))^k
k_opt ≈ (m/n) ln 2
```

目標偽陽性率pに必要なビット数は概ねm≈-n ln p/(ln 2)²である。理想的な一様性・独立性を仮定した近似なので、実装とワークロードで実験して確認する。

## 2. Pythonの例

```python
import hashlib
import math

class Bloom:
    def __init__(self, capacity: int, error: float):
        if capacity <= 0 or not 0 < error < 1:
            raise ValueError("invalid configuration")
        self.m = math.ceil(-capacity * math.log(error) / math.log(2)**2)
        self.k = max(1, round(self.m / capacity * math.log(2)))
        self.bits = bytearray((self.m + 7) // 8)

    def positions(self, key: str):
        digest = hashlib.sha256(key.encode("utf-8")).digest()
        a = int.from_bytes(digest[:16], "big")
        b = int.from_bytes(digest[16:], "big") or 1
        for i in range(self.k):
            yield (a + i * b) % self.m

    def add(self, key):
        for pos in self.positions(key):
            self.bits[pos // 8] |= 1 << (pos % 8)

    def maybe_contains(self, key):
        return all(self.bits[p // 8] & (1 << (p % 8))
                   for p in self.positions(key))

bf = Bloom(1000, 0.01)
for i in range(1000):
    bf.add(f"stored-{i}")
assert all(bf.maybe_contains(f"stored-{i}") for i in range(1000))
false_positives = sum(
    bf.maybe_contains(f"other-{i}") for i in range(10000)
)
print("empirical FPR:", false_positives / 10000)
```

二つのハッシュ値を組み合わせてk個の位置を生成する教育用のdouble hashing実装である。目標誤り率は近似値であり、測定値が固定されたり正確に1%になったりする保証はない。

## 3. 削除が難しい理由

一つのビットを複数の項目が共有することがある。ある項目を削除するときにそのビットを0に戻すと、別の項目に偽陰性が生じ得る。削除が必要ならCounting Bloom Filterや正確なデータ構造を検討する。

設計容量を大幅に超えて挿入するとビットの大半が1になり、偽陽性が増加する。登録数と占有率を監視し、必要なら再構築や拡張の方針を決める。

## 4. 業務での利用と検証

大規模キャッシュではキーが確実に存在しない場合に高コストのストレージ照会を省略できる。存在の可能性がある場合は正確なストレージで確認する。権限付与や決済処理など厳密な判定が必要な作業を陽性結果だけで実行してはいけない。

登録済みデータの偽陰性がないことを確認し、未登録データで偽陽性率を測定する。メモリ容量とハッシュ計算のコストも比較する。

## 参考資料

- [Bloom, Space/time trade-offs in hash coding with allowable errors (1970)](https://doi.org/10.1145/362686.362692)
- [Kirsch and Mitzenmacher, Less Hashing, Same Performance (2006)](https://doi.org/10.1007/11841036_42)
