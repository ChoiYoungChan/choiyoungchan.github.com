---
layout: single
lang: ja
locale: ja-JP
title: "C++20 std::jthreadとstop_token：協調的に終了できるバックグラウンド処理"
excerpt: "自動joinと協調的キャンセル、停止要求に対応する待機を実装例で理解する。"
description: "自動joinと協調的キャンセル、停止要求に対応する待機を実装例で理解する。"
permalink: /ja/cpp/cpp20-jthread-cooperative-cancellation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 12:30:20 +0900
last_modified_at: 2027-01-01 12:30:20 +0900
---

## アプリを終了してもバックグラウンドスレッドが終わらない理由

新しい作業を待つスレッドが終了要求後もブロックされ続けることがある。std::threadではjoinやdetachの管理が必要で、joinはワーカーが終わるまで待機する。C++20のstd::jthreadはjoin可能な状態で破棄されると停止を要求してjoinする。

## 1. 停止要求を認識する待機

std::stop_tokenを受け取るワーカーとcondition_variable_anyの停止対応waitを利用する。

```cpp
#include <condition_variable>
#include <iostream>
#include <mutex>
#include <thread>

int main() {
    std::mutex mutex;
    std::condition_variable_any cv;
    bool ready = false;

    std::jthread worker([&](std::stop_token token) {
        std::unique_lock lock(mutex);
        bool available = cv.wait(lock, token, [&] {
            return ready;
        });
        if (!available) {
            std::cout << "stop requested\n";
            return;
        }
        std::cout << "work ready\n";
    });

    worker.request_stop();
    worker.join();
}
```

C++20対応コンパイラで `g++ -std=c++20 -pthread demo.cpp -o demo` としてビルドする。readyは変更されないため、停止要求を受けたワーカーは `stop requested` を出力して正常終了する。停止要求がwaitより先に到着しても停止状態が確認される。

## 2. 停止要求と強制終了は異なる

stop_tokenは停止の意思を伝える。関数が要求を確認しなかったり、中断できないブロッキングI/Oに陥ったりするとjthreadの破棄に時間がかかる。定期的なキャンセル確認、適切なI/Oタイムアウト、中断可能なAPIが必要である。

## 3. リソースの寿命とロック

例のようにmutex、cv、readyをworkerより先に宣言する。逆順に破棄されるため、参照先の変数が破棄される前にworkerが終了する。workerが必要なmutexを保持したままjoinを待つとデッドロックする可能性がある。正常終了に加え、待機前、待機中、処理中のキャンセルも検証する。

## 参考資料

- [WG21 P0660R10: Stop Token and Joining Thread](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2019/p0660r10.pdf)
