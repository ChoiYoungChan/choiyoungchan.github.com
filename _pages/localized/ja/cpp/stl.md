---
layout: single
lang: ja
locale: ja-JP
title: "C++ Standard Template Library：コンテナ、アルゴリズム、イテレータ"
excerpt: "標準コンテナの選択とイテレータ範囲を使った汎用アルゴリズムを学びます。"
description: "標準コンテナの選択とイテレータ範囲を使った汎用アルゴリズムを学びます。"
permalink: /ja/cpp/stl/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-26
last_modified_at: 2027-01-01
---

## STL とは

Standard Template Library はテンプレートベースのコンテナ、アルゴリズム、イテレータを指す歴史的名称で、現在は C++ 標準ライブラリに組み込まれています。テンプレートによって互換性のある型に同じ実装を再利用できます。標準ライブラリはほかの機能も含みます。

## 1. コンテナ

| 種類 | コンテナ | 特徴 |
| --- | --- | --- |
| シーケンス | vector | 動的連続配列、ランダムアクセス、償却高速な末尾追加 |
| シーケンス | deque | 両端の高速挿入削除、ランダムアクセス |
| シーケンス | list | 双方向リスト、位置既知で定数時間挿入、ランダムアクセス不可 |
| シーケンス | forward_list | 単方向リストでリンク領域が少ない |
| シーケンス | array | 固定長 |
| 順序付き連想 | set / multiset | 整列キー、重複禁止／許可 |
| 順序付き連想 | map / multimap | キー値ペア、キー重複禁止／許可 |
| アダプタ | stack | LIFO |
| アダプタ | queue | FIFO |
| アダプタ | priority_queue | 比較子による最高優先度の取得、全範囲が整列とは限らない |

unordered の連想コンテナは整列の代わりにハッシュを使い、通常平均定数時間の探索です。アクセス形態・計算量・メモリ局所性を基準にします。挿入位置の探索やキャッシュミスが支配的なら list が vector より必ず速いわけではありません。

## 2. アルゴリズム

sort、find、copy、remove、transform、for_each は主に algorithm ヘッダ、accumulate は numeric ヘッダにあります。remove は残す要素を移動して新しい論理的末尾を返し、vector から実際に削除するには erase が必要です。erase-remove または C++20 の std::erase を利用します。sort はランダムアクセスを必要とするので list はメンバ sort を使います。

## 3. イテレータ

begin() は先頭（空なら end()）、end() は末尾の一つ先で逆参照不可です。++ は次への移動、-- は双方向以上のイテレータでのみ使用できます。* は逆参照可能な位置の要素にアクセスします。汎用アルゴリズムと実際のコンテナをつなぐ役割です。

## 完全な例

```cpp
#include <iostream>
#include <vector>
#include <algorithm>
#include <iterator>
#include <numeric>

int main() {
    std::vector<int> numbers{5, 2, 8, 1, 9, 4};
    std::sort(numbers.begin(), numbers.end());
    for (int num : numbers) std::cout << num << ' ';
    std::cout << '\n';

    auto it = std::find(numbers.begin(), numbers.end(), 8);
    if (it != numbers.end()) {
        std::cout << "Found 8 at index: " << std::distance(numbers.begin(), it) << '\n';
    }
    std::cout << "Total: " << std::accumulate(numbers.begin(), numbers.end(), 0) << '\n';
    numbers.erase(std::remove(numbers.begin(), numbers.end(), 2), numbers.end());
}
```

整列後の期待値は 1 2 4 5 8 9、8 の添字は 4、合計は 29 です。erase-remove で値 2 を削除します。構造変更後には保持していたイテレータを再確認します。vector の再割り当てで参照・イテレータが無効になる一方、規則はコンテナごとに異なります。

## 利点と注意点

標準化された汎用コードは再利用性、生産性、移植性と計算量の契約を提供します。ただしすべての負荷で最速を保証するわけではありません。適切なコンテナを選択し、代表的な操作を計測してイテレータの寿命を確認しましょう。
