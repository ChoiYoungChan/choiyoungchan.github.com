---
layout: single
lang: ja
locale: ja-JP
title: "C++ の State パターン：状態オブジェクトで振る舞いを切り替える"
excerpt: "自己破棄に依存せずラジオの状態機械を実装する例です。"
description: "自己破棄に依存せずラジオの状態機械を実装する例です。"
permalink: /ja/design-pattern/state/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-28
last_modified_at: 2027-01-01
---

## State パターンとは

コンテキストの現在状態を表すオブジェクトへ操作を委譲する振る舞いデザインパターンです。有効な状態オブジェクトの交換によって要求に対する応答が変わります。自動販売機が投入前、投入後、商品提供中で異なる動作をすることに似ています。

Context は現在の状態を所有または参照し、State インターフェースは操作やイベントを定義します。具体的な状態は振る舞いと必要に応じた遷移を定義します。

## 動作と遷移表

クライアントは Radio に On、Off、Play を要求します。コンテキストは現在状態へイベントを渡し、状態は交換用の状態または現状態を保持することを示す結果を返します。

| 現状態 | On | Off | Play |
| --- | --- | --- | --- |
| Off | On へ遷移 | Off のまま | 再生拒否 |
| On | On のまま | Off へ遷移 | 再生 |

## C++ の実装

```cpp
#include <cassert>
#include <iostream>
#include <memory>

enum class Event { On, Off, Play };

class RadioState {
public:
    virtual ~RadioState() = default;
    // Return a new state, or nullptr to remain in the current state.
    virtual std::unique_ptr<RadioState> Handle(Event event) const = 0;
    virtual bool IsOn() const = 0;
};

class RadioOn final : public RadioState {
public:
    std::unique_ptr<RadioState> Handle(Event event) const override;
    bool IsOn() const override { return true; }
};

class RadioOff final : public RadioState {
public:
    std::unique_ptr<RadioState> Handle(Event event) const override {
        if (event == Event::On) {
            std::cout << "Turning Radio ON\n";
            return std::make_unique<RadioOn>();
        }
        if (event == Event::Off) std::cout << "Radio is already OFF\n";
        else std::cout << "Can't Play. Radio is OFF\n";
        return nullptr;
    }
    bool IsOn() const override { return false; }
};

std::unique_ptr<RadioState> RadioOn::Handle(Event event) const {
    if (event == Event::Off) {
        std::cout << "Turning Radio OFF\n";
        return std::make_unique<RadioOff>();
    }
    if (event == Event::On) std::cout << "Radio is already ON\n";
    else std::cout << "Playing Radio\n";
    return nullptr;
}

class Radio {
    std::unique_ptr<RadioState> state_ = std::make_unique<RadioOff>();
public:
    void Dispatch(Event e) {
        // Replace only after Handle has returned.
        if (auto next = state_->Handle(e)) state_ = std::move(next);
    }
    void On() { Dispatch(Event::On); }
    void Off() { Dispatch(Event::Off); }
    void Play() { Dispatch(Event::Play); }
    bool IsOn() const { return state_->IsOn(); }
};

int main() {
    Radio radio;
    assert(!radio.IsOn());
    radio.On();
    radio.Play();
    radio.Off();
    radio.Play();
    radio.Off();
    radio.On();
    radio.On();
    assert(radio.IsOn());
}
```

元の例は不完全型を通じた呼び出しと、状態自身のメソッド内部での delete this に依存していました。修正版では関係する型が定義されてからメソッドを定義し、置換状態を unique_ptr で返します。Handle 終了後に Context が交換するため寿命管理が明確です。

出力はオン、再生、オフ、再生拒否、既にオフ、オン、既にオンの順です。最終 assert で On を確認します。要求処理は assert の外で実行するためリリースビルドでも省略されません。

## 長所とトレードオフ

状態依存ロジックを分離して遷移を明確にし、保守性を高めます。無関係な処理を変更せず新しい状態を追加しやすくなりますが、遷移規則や共通インターフェースの変更が不要とは限らず、開放閉鎖原則を無条件で保証しません。小型クラスが多いと複雑になるため、単純な二〜三状態なら enum と遷移関数の方が分かりやすい場合があります。

ゲームキャラクターの行動、ネットワーク接続、文書の編集・閲覧、注文処理などに利用します。反復イベントや無効な遷移も含め状態とイベントの全組を検証し、マルチスレッドでは状態遷移と関連副作用を直列化・同期します。
