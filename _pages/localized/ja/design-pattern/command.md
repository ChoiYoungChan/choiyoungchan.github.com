---
layout: single
lang: ja
locale: ja-JP
title: "C++ の Command パターン：要求・呼び出し者・受信者を分離する"
excerpt: "操作をオブジェクトとしてカプセル化し、所有権と実行順序を管理します。"
description: "操作をオブジェクトとしてカプセル化し、所有権と実行順序を管理します。"
permalink: /ja/design-pattern/command/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-15
last_modified_at: 2027-01-01
---

## Command パターンとは

操作要求をオブジェクトにカプセル化する振る舞いパターンです。実行を要求する呼び出し者（Invoker）と実際の処理を行う受信者（Receiver）を分離します。レストランの店員が調理方法を知らずに注文を厨房に伝えることに似ています。

## 構成と動作

| 構成要素 | 役割 |
| --- | --- |
| Command | 実行インターフェース |
| 具体的な Command | 受信者と要求パラメータを保持 |
| Receiver | 実際の処理を行う |
| Invoker | 具体的な処理先に依存せず Execute を呼ぶ |
| Client | 受信者と Command を構築・接続する |

クライアントは具体的なコマンドを生成して呼び出し者に渡し、実行を起動します。各実装は適切な受信者の操作を呼び出します。

## リモコンの例

```cpp
#include <iostream>
#include <memory>
#include <vector>

class Command {
public:
    virtual ~Command() = default;
    virtual void Execute() = 0;
};

class Light {
public:
    void TurnOn() { std::cout << "Light is ON\n"; }
    void TurnOff() { std::cout << "Light is OFF\n"; }
};

class TurnOnCommand final : public Command {
    Light& light_;
public:
    explicit TurnOnCommand(Light& light) : light_(light) {}
    void Execute() override { light_.TurnOn(); }
};

class TurnOffCommand final : public Command {
    Light& light_;
public:
    explicit TurnOffCommand(Light& light) : light_(light) {}
    void Execute() override { light_.TurnOff(); }
};

class RemoteControl {
    std::vector<std::unique_ptr<Command>> commands_;
public:
    void SetCommand(std::unique_ptr<Command> cmd) {
        if (cmd) commands_.push_back(std::move(cmd));
    }
    void PressButton() {
        for (const auto& cmd : commands_) cmd->Execute();
    }
};

int main() {
    Light light;
    RemoteControl remote;
    remote.SetCommand(std::make_unique<TurnOnCommand>(light));
    remote.SetCommand(std::make_unique<TurnOffCommand>(light));
    remote.PressButton();
}
```

呼び出し者は vector 内の unique_ptr でコマンドを所有し、コマンドは Light の参照を借用します。main では Light がリモコンより長寿命です。元の所有権が暗黙の生ポインタ配列を明示的な所有に置き換え、二重解放を回避します。PressButton は登録順に全コマンドを実行し、次を表示します。

    Light is ON
    Light is OFF

登録済みアクション一覧なので、再度ボタンを押すと同じコマンドを再実行します。一度だけの実行や削除が必要なら消費型のキューを実装します。

## 長所・限界・用途

呼び出し者と受信者の結合を弱め、遅延実行、複数要求の合成、ログ、Undo/Redo などを実現しやすくします。Undo は逆操作や以前の状態の保存が必要であり、コマンド化だけでは自動的に戻せません。Redo、障害、冪等性、取り消せない外部効果についても別の契約を設計します。種類が多いとクラス数が増えるため、小さい同質なコマンド集合ならラムダ式や型付き関数オブジェクトも選択肢です。

メニュー、GUI ボタン、ゲーム入力、エディタ履歴などに利用します。テスト用受信者で呼び出しと順序を検証し、キューや非同期処理の場合は受信者の寿命、キャンセル、再試行による重複効果を考慮します。
