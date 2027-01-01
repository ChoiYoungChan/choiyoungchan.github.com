---
layout: single
lang: ja
locale: ja-JP
title: "C++ の有限状態機械（FSM）：状態、イベント、遷移"
excerpt: "明示的な遷移規則でイベント駆動の動作をモデル化するドア状態の例です。"
description: "明示的な遷移規則でイベント駆動の動作をモデル化するドア状態の例です。"
permalink: /ja/cpp/fsm/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-03
last_modified_at: 2027-01-01
---

## FSM とは

有限状態機械は有限個の状態と遷移で動作をモデル化します。機械はある時点で定義済みの一状態にあり、入力イベントに応じ遷移規則で別状態に移ります。信号機の赤・青・黄の繰り返しが分かりやすい例です。FSM は特定のデザインパターンより広いモデルで、オブジェクト指向の State パターンは実装法の一つです。

## 構成と動作

状態は待機、歩行、ジャンプなどのモードを表し、イベント（入力、経過時間、完了通知）が遷移を引き起こします。初期状態から開始し、終了状態は必要に応じて定義します。イベント受信、規則の参照、遷移と関連動作の実行を繰り返します。

状態図では状態をノード、遷移を矢印で表し、状態遷移表では状態とイベントの組を明示的に列挙します。どちらも体系的なテストに役立ちます。

## ドア状態遷移表

| 状態 | 受理イベント | 次状態 |
| --- | --- | --- |
| CLOSED | OPEN_BUTTON_PRESSED | OPENING |
| OPENING | FULLY_OPENED | OPEN |
| OPEN | CLOSE_BUTTON_PRESSED | CLOSING |
| CLOSING | FULLY_CLOSED | CLOSED |

このデモはほかのイベントを無視します。実際の機械では用途に応じた異常状態とインターロックが必要で、ここでは物理制御器ではなく抽象ソフトウェアモデルを示します。

```C++
#include <iostream>

enum class DoorState {
    CLOSED,
    OPEN,
    OPENING,
    CLOSING
};

enum class DoorEvent {
    OPEN_BUTTON_PRESSED,
    CLOSE_BUTTON_PRESSED,
    FULLY_OPENED,
    FULLY_CLOSED
};

void HandleEvent(DoorState& currentState, DoorEvent event) {
    switch (currentState) {
        case DoorState::CLOSED:
            if (event == DoorEvent::OPEN_BUTTON_PRESSED) {
                std::cout << "Opening the door..." << std::endl;
                currentState = DoorState::OPENING;
            }
            break;
        case DoorState::OPEN:
            if (event == DoorEvent::CLOSE_BUTTON_PRESSED) {
                std::cout << "Closing the door..." << std::endl;
                currentState = DoorState::CLOSING;
            }
            break;
        case DoorState::OPENING:
            if (event == DoorEvent::FULLY_OPENED) {
                std::cout << "Door is fully opened." << std::endl;
                currentState = DoorState::OPEN;
            }
            break;
        case DoorState::CLOSING:
            if (event == DoorEvent::FULLY_CLOSED) {
                std::cout << "Door is fully closed." << std::endl;
                currentState = DoorState::CLOSED;
            }
            break;
    }
}

int main() {
    DoorState currentState = DoorState::CLOSED;

    HandleEvent(currentState, DoorEvent::OPEN_BUTTON_PRESSED);
    HandleEvent(currentState, DoorEvent::FULLY_OPENED);
    HandleEvent(currentState, DoorEvent::CLOSE_BUTTON_PRESSED);
    HandleEvent(currentState, DoorEvent::FULLY_CLOSED);

    return 0;
}
```

期待出力は開く、完全に開く、閉じる、完全に閉じるの順で、最終状態は CLOSED です。許可遷移、無視されるイベント、反復イベント、終了・障害方針を検証しましょう。

## 長所・限界・用途

状態を明示すると設計、実装、検証、テストがしやすくなります。組合せで状態数が爆発するなら階層状態など別のモデルを検討します。ゲーム AI、字句解析、ネットワークプロトコル、イベント駆動システムなどに使用します。一般の文脈自由構文解析にはスタック等より強いモデルが必要なことがあり、コンパイラの解析すべてが有限オートマトンで表せるわけではありません。
