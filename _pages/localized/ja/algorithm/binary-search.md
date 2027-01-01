---
layout: single
lang: ja
locale: ja-JP
title: "C++の二分探索：binary_search・lower_bound・upper_bound"
excerpt: "整列済みランダムアクセスデータでの二分探索と境界検索、endイテレータに対する安全な処理。"
description: "整列済みランダムアクセスデータでの二分探索と境界検索、endイテレータに対する安全な処理。"
permalink: /ja/algorithm/binary-search/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-04-05
last_modified_at: 2027-01-01 22:40:00 +0900
---

## 二分探索の原理

二分探索は整列済みデータの中央と目標値を比較し、毎回探索範囲を半分に絞ります。昇順で中央値が目標より小さければ左側を、大きければ右側を除外します。一致すれば成功、範囲が空なら見つかりません。中央インデックスの計算は`lo + (hi-lo)/2`とすると加算オーバーフローを避けやすくなります。

整列済みvectorでは比較回数がO(log n)で、線形探索のO(n)より効率的です。要素数を2倍にしても比較回数は概ね1回増えるだけです。ただしデータは比較順序に従って整列されている必要があります。一回だけ検索するための整列は線形探索より高コストになる場合もあります。ランダムアクセスでないイテレータでは移動回数が線形になることもあります。

## 境界検索

| 操作 | 意味 |
| --- | --- |
| binary_search | 同じ値があるか |
| lower_bound | 目標値以上の最初の要素 |
| upper_bound | 目標値より大きい最初の要素 |

重複要素は半開区間[lower_bound, upper_bound)に含まれます。両関数はendを返すことがあるため、確認せずに参照してはいけません。

## C++実装例

```cpp
#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> a{2,5,8,12,16,23,38,56,72,91};
    std::cout << std::boolalpha
              << std::binary_search(a.begin(), a.end(), 23) << '\n'
              << std::binary_search(a.begin(), a.end(), 42) << '\n';
    for (int target : {15,16,100}) {
        auto l = std::lower_bound(a.begin(), a.end(), target);
        auto u = std::upper_bound(a.begin(), a.end(), target);
        std::cout << target << ": lower=" << l-a.begin()
                  << ", upper=" << u-a.begin() << '\n';
        if (l != a.end() && *l == target)
            std::cout << "found at " << l-a.begin() << '\n';
    }
}
```

期待結果は23がtrue、42がfalseです。15の下限・上限は4/4、16は4/5、100は10/10です。原文の例に範囲外の検索を追加し、endの誤参照を防いでいます。

降順の配列では対応する比較関数を用います。空配列、重複値、最小値・最大値も検証しましょう。
