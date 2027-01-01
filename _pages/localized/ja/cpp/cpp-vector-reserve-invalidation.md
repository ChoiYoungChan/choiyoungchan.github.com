---
layout: single
lang: ja
locale: ja-JP
title: "C++ std::vector の reserve と resize：イテレータ無効化を理解する"
excerpt: "サイズと容量、再割り当て、償却計算量、erase-remove を C++ の例で理解します。"
description: "サイズと容量、再割り当て、償却計算量、erase-remove を C++ の例で理解します。"
permalink: /ja/cpp/cpp-vector-reserve-invalidation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## reserve の後、なぜ vector[0] が使えないのか

std::vector は可変長の要素列を連続領域に格納します。将来の要素に備えて領域を確保することと、実際の要素を生成することは異なります。

```cpp
#include <cassert>
#include <vector>

int main() {
    std::vector<int> v;
    v.reserve(100);
    assert(v.size() == 0);
    assert(v.capacity() >= 100);

    // v[0] = 42; // 添字 0 に要素が存在しない。
    v.push_back(42);
    assert(v[0] == 42);

    v.resize(10);
    assert(v.size() == 10);
    assert(v[9] == 0);
}
```

reserve(n) は少なくとも n 個分の容量を要求しますが、size は変わりません。resize(n) は実際の要素数を変更し、不要な要素を破棄し、必要な要素を生成します。コメントアウトされている添字アクセスはまだ要素がないため不正です。

## 1. イテレータの無効化

```cpp
std::vector<int> nums{1, 2, 3};
const auto next = nums.capacity() + 1;
auto it = nums.begin();
nums.reserve(next);
// next が以前の容量を超えるため、再割り当て後は it を使用しない。
it = nums.begin();
assert(*it == 1);
```

格納領域が再割り当てされると以前の要素を指していたポインタ・参照・イテレータが無効になります。サイズが同じでもアドレスが変わらないとは限りません。

| 操作 | 無効化条件 |
| --- | --- |
| reserve | 再割り当て時はすべて |
| push_back | 再割り当て時はすべて、それ以外は以前の end |
| erase | 削除位置以降のイテレータと参照 |

## 2. 反復処理中の削除

```cpp
#include <vector>
#include <cassert>

int main() {
    std::vector<int> values{1, 2, 3, 4, 5, 6};
    for (auto it = values.begin(); it != values.end();) {
        if (*it % 2 == 0) {
            it = values.erase(it);
        } else {
            ++it;
        }
    }
    assert((values == std::vector<int>{1, 3, 5}));
}
```

erase は削除後の次の要素を指すイテレータを返します。無効になった以前のイテレータをインクリメントしてはいけません。個別の削除を繰り返すと、要素の移動が最悪 O(n²) になります。

C++20 以降では std::erase_if(values, [](int n){ return n % 2 == 0; }); を使用できます。それ以前では remove_if の返した位置から末尾まで erase する方法を用います。大量の要素削除も線形時間で処理できます。

## 3. 計算量と reserve の戦略

push_back は償却 O(1) です。ただし再割り当てを伴う一回の呼び出しは O(n) のコピーやムーブを要します。容量の増加率は実装に依存します。追加数が予測できるならループ前に reserve を一度呼び出し、reserve(size()+1) の繰り返しで幾何級数的な容量増加を妨げないようにします。

## 4. 検証

数十個から数十万個まで push し、capacity の変化を記録します。長期間保持するポインタやイテレータが再割り当てをまたいで使用されないか確認します。AddressSanitizer は一部の不正なメモリアクセスを検出できますが、すべてのイテレータ誤用を見つけるわけではありません。空の vector や途中・末尾の削除もテストします。

## 参考資料

- [C++ Working Draft: vector capacity](https://eel.is/c++draft/vector.capacity)
- [C++ Working Draft: vector modifiers](https://eel.is/c++draft/vector.modifiers)
