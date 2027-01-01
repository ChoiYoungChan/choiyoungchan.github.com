---
layout: single
lang: ja
locale: ja-JP
title: "C++ の同期処理と非同期処理：std::future の例"
excerpt: "ブロッキング呼び出し、非同期タスク、future、応答性、依存順序を比較します。"
description: "ブロッキング呼び出し、非同期タスク、future、応答性、依存順序を比較します。"
permalink: /ja/cpp/synchronous-asynchronous/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-01-28
last_modified_at: 2027-01-01
---

## 同期処理と非同期処理

同期呼び出しは処理の完了まで待機してから呼び出し側に戻ります。非同期処理は呼び出し側が続けて別の作業を実行でき、完了はイベント、コールバック、promise/future、ポーリングなどで受け取ります。非同期が必ず専用 OS スレッドを使うわけではなく、API の実行方式に依存します。

[関連記事：C# の同期と非同期](https://choiyoungchan.github.io/c%20sharp/synchronous-asynchronous/)。

## 動作の流れ

同期：要求→待機→結果取得→次の処理。非同期：要求→独立作業を継続→完了を受信→必要時に結果使用。

![元の同期処理と非同期処理の比較図](https://github.com/user-attachments/assets/b84ceb6e-b6ae-4a01-b950-4f3d4a7d44a2)

## 長所と短所

| | 同期 | 非同期 |
| --- | --- | --- |
| 長所 | 単純で完了順序が明確 | UI の応答性、I/O と処理の重ね合わせ |
| 短所 | 呼び出しスレッドが待つ | 調整と障害処理が複雑 |
| 用途 | 順序依存の短い処理 | 大きなファイル読込、通信、SDK 初期化 |

一つのスレッドが待機しても CPU 全体が停止するとは限らず、他のスレッド・プロセスは実行できます。非同期処理も依存関係の順序調整が必要です。並列実行は複数コアを利用する場合があります。

## C++ の例

```cpp
#include <iostream>
#include <future>
#include <chrono>
#include <thread>

int long_operation(int x) {
    std::this_thread::sleep_for(std::chrono::seconds(2));
    return x * 2;
}

int main() {
    std::cout << "Start synchronous\n";
    int immediate = long_operation(5);
    std::cout << "Result: " << immediate << '\n';

    std::cout << "Start asynchronous\n";
    auto result = std::async(std::launch::async, long_operation, 5);
    std::cout << "Doing other work...\n";
    std::cout << "Result: " << result.get() << '\n';
    std::cout << "End\n";
}
```

同期側は約二秒後に結果を表示します。非同期側は同じ操作の実行中に "Doing other work..." を表示できます。get() は必要に応じて待機し結果を取得するか、保存された例外を再送出します。std::launch::async は非同期実行を明示しますが、既定ポリシーは deferred 実行を選ぶことがあります。future は一般的なキャンセル手段ではなく、一部の async future は破棄時にも待機します。

UI プログラムではフレームワークが許容しない限りワーカースレッドから UI オブジェクトを変更せず、完了を UI スレッドへ通知します。寿命・キャンセル・タイムアウトを設計し、経過時間と応答性を別々に測定しましょう。
