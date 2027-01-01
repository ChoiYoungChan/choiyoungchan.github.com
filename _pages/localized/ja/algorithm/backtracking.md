---
layout: single
lang: ja
locale: ja-JP
title: "C++のバックトラッキング：N-Queensの探索範囲を枝刈りする"
excerpt: "状態空間木の深さ優先探索と枝刈りを、N-QueensのC++実装で学ぶ。"
description: "状態空間木の深さ優先探索と枝刈りを、N-QueensのC++実装で学ぶ。"
permalink: /ja/algorithm/backtracking/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-05
last_modified_at: 2027-01-01 22:40:00 +0900
---

## バックトラッキングとは

バックトラッキングは部分解を状態空間木のノードとみなして体系的に探索する方法です。候補を選び、制約を確認し、再帰で解を伸ばした後、選択を取り消します。現在の部分解から有効な解が得られないことが分かれば枝刈りを行います。総当たりを減らせますが、最悪の場合は指数的な計算量が残ります。

正しい枝刈りでは、有効解を含まないと証明できる枝だけを除外します。その条件を守れば全解を列挙でき、最初の解だけで停止する場合とは目的が異なります。

応用例は数独、部分集合、組合せ、順列、迷路探索、N-Queensです。

## N-Queensの例

各行にクイーンを一つ配置します。同じ列にある場合、または列の差の絶対値が行の差に等しい場合は衝突です。配列colに各行の列番号を保存し、無効な部分配置を直ちに除外します。再帰から戻る際に列をリセットし、探索状態を明示します。

```cpp
#include <cstdlib>
#include <iostream>
#include <vector>

bool safe(const std::vector<int>& col, int row, int c) {
    for (int prev = 0; prev < row; ++prev)
        if (col[prev] == c || std::abs(col[prev]-c) == row-prev)
            return false;
    return true;
}
int search(std::vector<int>& col, int row) {
    int n = static_cast<int>(col.size());
    if (row == n) {
        for (int c : col) {
            for (int j=0; j<n; ++j) std::cout << (c==j ? "Q " : ". ");
            std::cout << '\n';
        }
        std::cout << '\n';
        return 1;
    }
    int count=0;
    for (int c=0; c<n; ++c) {
        if (!safe(col, row, c)) continue;
        col[row]=c;
        count += search(col, row+1);
        col[row]=-1;
    }
    return count;
}
int main() {
    std::vector<int> col(4, -1);
    int count = search(col, 0);
    std::cout << "solutions: " << count << '\n';
}
```

N=4の期待解は二つで、列番号は[1,3,0,2]と[2,0,3,1]です。N=2とN=3は解がありません。Nを増やすと探索量は急増します。列と二種類の対角線の使用状況を真偽値配列やビットマスクで管理すると、制約確認のコストを削減できます。

再帰の深さは探索ノード数ではなくNです。迷路でも、現在の経路に関する状態を適切に記録・復元します。永久的な訪問済み状態が目的に合うかは問題ごとに異なります。
