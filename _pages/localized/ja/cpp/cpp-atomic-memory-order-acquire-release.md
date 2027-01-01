---
layout: single
lang: ja
locale: ja-JP
title: "C++ std::atomic のメモリ順序：relaxed と acquire-release の使い分け"
excerpt: "原子的操作、happens-before、release/acquire によるデータ公開を実行可能な C++ コードで確認します。"
description: "原子的操作、happens-before、release/acquire によるデータ公開を実行可能な C++ コードで確認します。"
permalink: /ja/cpp/cpp-atomic-memory-order-acquire-release/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## atomic 変数があれば共有データはすべて安全か

共有オブジェクトへの同時読み書きは C++ のメモリモデルに従う必要があります。atomic 型は当該オブジェクトへの操作の原子性を保証しますが、無関係な通常変数の同期まで自動的に提供するわけではありません。memory_order は順序保証の強さを表します。CPU 固有の挙動ではなく、プログラムの不変条件に基づいて選択します。

## 1. 独立した統計カウンタは relaxed で十分

```cpp
#include <atomic>
#include <cassert>
#include <thread>

int main() {
    std::atomic<int> count{0};
    auto work = [&] {
        for (int i = 0; i < 10000; ++i)
            count.fetch_add(1, std::memory_order_relaxed);
    };
    std::thread a(work), b(work);
    a.join();
    b.join();
    assert(count.load(std::memory_order_relaxed) == 20000);
}
```

relaxed でも fetch_add は原子的な read-modify-write です。各スレッドが 10,000 回加算し、join が終了を待つため、期待値は 20,000 です。このカウンタは別データの公開を示すものではないので relaxed で十分です。ただし進捗表示の値が増加しても、別のバッファの準備ができたとは限りません。

## 2. acquire-release で生産者から消費者にデータを公開する

```cpp
#include <atomic>
#include <cassert>
#include <thread>

int main() {
    int payload = 0;
    std::atomic<bool> ready{false};

    std::thread producer([&] {
        payload = 42;
        ready.store(true, std::memory_order_release);
    });
    std::thread consumer([&] {
        while (!ready.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        assert(payload == 42);
    });

    producer.join();
    consumer.join();
}
```

acquire load が release store によって書かれた true を読み取ると、両者は synchronizes-with 関係にあります。payload の書き込みは release より前、読み込みは acquire より後に順序付けられるため、推移律によって happens-before が成立します。

| 生産者 | 消費者 |
| --- | --- |
| payload = 42 を書く | ready を待つ |
| release: ready = true | acquire: true を観測 |
| 以後は変更しない | payload を読む |

この例は一度だけ公開する one-shot 方式です。生産者が一つで以後の payload の変更がないことが前提です。複数回の公開や複数生産者には追加プロトコル、所有権移譲、あるいはロックが必要です。

## 3. 両方を relaxed に変更した場合

ready 自体の原子性は維持されます。しかし通常変数 payload の読み書きを結ぶ synchronizes-with がなくなり、データ競合と未定義動作が発生し得ます。ある CPU で偶然正常に動作しても、移植可能で正しいプログラムにはなりません。

既定の seq_cst は規定の制約下で sequentially consistent 操作の全順序など、より強い保証を提供します。弱い順序を採用する前に保護対象と性能上のボトルネックを確認しましょう。

## 4. 検証と限界

```sh
g++ -std=c++17 -O1 -g -fsanitize=thread main.cpp -pthread -o main
./main
```

ThreadSanitizer は実行経路の一部の競合を検出できます。検出されないことは正しさの証明ではありません。実行されなかったスケジュールや競合を伴わない論理エラーもあります。yield による待機は教育用であり、長時間の待機には C++20 の atomic wait/notify や述語付き condition_variable を検討してください。

## 参考資料

- [C++ Working Draft: order and consistency](https://eel.is/c++draft/atomics.order)
- [C++ Working Draft: data races](https://eel.is/c++draft/intro.races)
- [Clang ThreadSanitizer](https://clang.llvm.org/docs/ThreadSanitizer.html)
