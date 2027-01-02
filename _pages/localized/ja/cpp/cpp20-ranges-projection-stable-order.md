---
layout: single
lang: ja
locale: ja-JP
title: "C++20 RangesのProjection：構造体の安定ソートと二分探索"
excerpt: "メンバーを射影して構造体を並べ替え、stable_sortとlower_boundの前提条件を確認する。"
description: "メンバーを射影して構造体を並べ替え、stable_sortとlower_boundの前提条件を確認する。"
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /ja/cpp/cpp20-ranges-projection-stable-order/
---

バッチ処理キューは優先度順、ログ画面は名前順というように、同じ構造体でも必要な順序は異なる。構造体自体に特定の比較演算子を埋め込むと別の利用箇所と衝突しやすい。キーの抽出と比較を分離して考える。

![メンバーを射影して構造体を並べ替え、stable_sortとlower_boundの前提条件を確認する。](/assets/images/coding/2027-01-02-cpp20-ranges-projection-stable-order-ja.svg)

## 1. 射影と比較関数の役割

射影は比較の直前にレコードからキーを取り出す。p(x)=x.priority とすると比較は comp(p(a), p(b)) になる。&Task::priority のようなメンバーポインタや、複合キーをタプルとして返すラムダを渡せる。比較関数は狭義弱順序を満たす必要がある。<= は同値な要素自身より小さいと判定するため不適切である。

stable_sortは同値キーの入力順を維持する。通常のranges::sortにはその保証がない。同じ優先度なら受付順を維持するキューでは安定ソートが適している。

## 2. C++20で動く再現例

小さい優先度を先に処理し、同じ優先度では受付順を維持する。g++ -std=c++20 main.cpp -o demo でビルドできる。

```cpp
#include <algorithm>
#include <cassert>
#include <iostream>
#include <ranges>
#include <string>
#include <vector>

struct Task {
    int priority;
    std::string name;
};

int main() {
    std::vector<Task> jobs{ {3, "export"}, {1, "parse"},
                           {3, "notify"}, {2, "validate"}};

    std::ranges::stable_sort(jobs, std::ranges::less{},
                             &Task::priority);

    auto it = std::ranges::lower_bound(jobs, 3,
                                      std::ranges::less{},
                                      &Task::priority);
    assert(it != jobs.end() && it->priority == 3);
    assert(it->name == "export"); // equal priorities retain order
    for (const auto& job : jobs)
        std::cout << job.name << ' ';
    std::cout << '\n';
}
```

**期待される出力**

```text
parse validate export notify
```

## 3. 探索の前提条件と計算量

lower_boundは対象未満でない最初の位置を返す。範囲が比較条件に関してpartitionされている必要があり、通常は同じ比較関数・射影で事前に整列する。end以外の結果でもキーの一致は別途確認する。名前順で整列して優先度で探索するのは前提条件違反である。

ranges::sortの比較回数はO(n log n)。stable_sortは作業メモリに余裕があればO(n log n)、不足時はO(n log² n)になり得る。vectorのlower_boundではO(log n)回の比較を行うが、前方イテレータでは移動回数が線形となる場合もある。

## 4. 実務での検証と選択

- 同じキーのレコードを3件用意し、相対順序をテストする。
- 空の配列と検索失敗を確認し、endを参照しない。
- 優先度を変更したら、探索前に整列状態を復元する。
- ロケールに依存する文字列順序は、照合方針を明示する。

小さい配列では線形探索で十分な場合もある。一度のソート費用を多数の検索へ分散できるが、更新頻度が高ければ順序付き索引を検討する。

## 参考資料

- [C++20 / Ranges](https://eel.is/c++draft/alg.sorting)
