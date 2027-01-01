---
layout: single
lang: ja
locale: ja-JP
title: "C++ のスレッド：並行処理、mutex、ライフサイクル"
excerpt: "複数タスクの実行、共有資源保護、ワーカースレッドの終了待機を学びます。"
description: "複数タスクの実行、共有資源保護、ワーカースレッドの終了待機を学びます。"
permalink: /ja/cpp/thread/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-11-08
last_modified_at: 2027-01-01
---

## スレッドとは

プロセス内の実行の流れです。スレッド同士はコード、ヒープ、グローバルデータなどを共有し、それぞれ実行状態とスタックを持ちます。並行処理は処理の進行が重なること、並列処理は複数コアなどで同時に実行されることを意味します。

## 長所と短所

UI の応答性を維持し、独立した CPU 処理を分散し、共有メモリを通じてデータを交換できます。一方、コンテキストスイッチ、競合、デッドロック、スケジュール依存の障害の再現困難などの負担があります。スレッド過多は処理量を低下させる場合があります。同期手段は mutex、セマフォ、atomic、条件変数などです。

GUI のバックグラウンド処理、通信要求、並列計算、ゲーム処理、描画・音声などで使用しますが、フレームワーク固有のスレッド規則を守る必要があります。

## 使用例

```cpp
#include <iostream>
#include <thread>
#include <chrono>
#include <mutex>

std::mutex mtx;

void worker_thread(int id) {
    for (int i = 0; i < 5; ++i) {
        {
            std::lock_guard<std::mutex> lock(mtx);
            std::cout << "Thread " << id << ": Count " << i << '\n';
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }
}

int main() {
    std::thread t1(worker_thread, 1);
    std::thread t2(worker_thread, 2);
    {
        std::lock_guard<std::mutex> lock(mtx);
        std::cout << "Main thread continues...\n";
    }
    t1.join();
    t2.join();
    std::cout << "All threads finished.\n";
}
```

g++ -std=c++17 -pthread main.cpp -o app でコンパイルします。二つのワーカーがそれぞれ 0〜4 の値を表示し、main のメッセージは途中に入る場合があります。同時出力する経路をすべてロックして行の混在を防ぎ、sleep 前に解除して他のスレッドを進めます。join は両ワーカーの完了後に最後のメッセージを表示できるようにします。

## よくある問題

- 同じメモリ位置への競合アクセスが同期せず発生し、一方以上が非原子的な書き込みならデータ競合となり未定義動作です。
- デッドロックは循環待ちで起こります。一貫したロック順序や複数ロック用 scoped_lock を使い、タイムアウトだけで正しさを保証しないようにします。
- 過剰なスレッド生成はスケジューリング負担を増やすので、反復処理にはサイズを制限したプールを検討します。
- joinable な std::thread を破棄すると std::terminate が呼ばれます。join または明確な寿命管理を行い、C++20 jthread による RAII も検討します。
- 共有グローバル状態を最小化し、書き込みだけでなく関連する読み出しも保護します。

決定的な単体テスト、ストレス実行、ThreadSanitizer を併用しますが、動的検出器はすべての実行を網羅できません。
