---
layout: single
lang: ja
locale: ja-JP
title: "C++ std::scoped_lock：二つの mutex を取得するときのデッドロックを防ぐ"
excerpt: "C++17 の scoped_lock を使い、複数のロック取得を調整して共有状態の不変条件を守ります。"
description: "C++17 の scoped_lock を使い、複数のロック取得を調整して共有状態の不変条件を守ります。"
permalink: /ja/cpp/cpp-scoped-lock-deadlock-prevention/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01
---

## 二つの口座、二つのロック、デッドロック

口座 A から B へ 100 を移す一方、別スレッドが B から A へ送金する場面を想像します。一方が A の mutex を保持して B を待ち、他方が B を保持して A を待つと、どちらも進めません。これが循環待ちによるデッドロックです。

個々の mutex を RAII で管理することと、複数の取得を調整することは別問題です。

## 1. C++17 の scoped_lock

複数の mutex を std::scoped_lock に渡すとデッドロック回避アルゴリズムを用いて取得します。早期 return や例外でもスコープ離脱時に取得済みロックを解放します。

```cpp
#include <mutex>
#include <thread>
#include <cassert>

struct Account {
    std::mutex m;
    int balance;
    explicit Account(int n) : balance(n) {}
};

bool transfer(Account& from, Account& to, int amount) {
    if (&from == &to || amount <= 0) return false;
    std::scoped_lock lock(from.m, to.m);
    if (from.balance < amount) return false;
    from.balance -= amount;
    to.balance += amount;
    return true;
}

int main() {
    Account a(1000), b(1000);
    bool ok1 = false, ok2 = false;
    std::thread t1([&] { ok1 = transfer(a,b,100); });
    std::thread t2([&] { ok2 = transfer(b,a,50); });
    t1.join();
    t2.join();
    assert(ok1 && ok2);
    assert(a.balance == 950 && b.balance == 1050);
}
```

コンパイルは g++ -std=c++17 -pthread main.cpp -o transfer。期待結果は assert の失敗なく終了することです。送金処理そのものは assert の外にあり、NDEBUG を定義しても省略されません。最終残高は 950 と 1050、合計は 2000 のままです。

## 2. ロック範囲の設計

- 同一の非再帰 mutex を二度渡さない。例の自己送金チェックがこれを防ぎます。
- ロック中にネットワーク通信や未知のコールバックを実行しない。別ロックの取得や長時間待機につながり得ます。
- 共有状態を読み書きするすべての経路がロック規約に従う必要があります。一つの関数に scoped_lock を追加しても、他の非同期アクセスは保護されません。
- 実際の金融処理では整数範囲とオーバーフローも検証します。この例は同期に焦点を当てて小さな値を使っています。

ロック一つなら lock_guard、条件変数で途中解放や再取得が必要なら unique_lock を検討します。scoped_lock が無関係な外部資源の循環待ちをすべて除去するわけではありません。両方向の送金、自己送金、総資金の不変条件をテストし、繰り返し並行実行と競合検出器で確認します。

## 参考

- [C++ Core Guidelines: concurrency](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-concurrency)
- [RAII による資源管理](/cpp/cpp-raii-resource-cleanup/)
