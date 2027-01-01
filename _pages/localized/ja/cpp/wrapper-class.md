---
layout: single
lang: ja
locale: ja-JP
title: "C++ ラッパークラス：カプセル化、不変条件、演算子オーバーロード"
excerpt: "基本型を検証付きの統一インターフェースで包み、不変条件を保ちます。"
description: "基本型を検証付きの統一インターフェースで包み、不変条件を保ちます。"
permalink: /ja/cpp/wrapper-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-10-08
last_modified_at: 2027-01-01
---

## ラッパークラスとは

基本型、資源、既存クラスなどをカプセル化し、より上位のインターフェースを提供するクラスです。抽象化、機能拡張、資源管理、妥当性検証、外部 API との互換性などに使用します。

内部データを隠し、制御されたメソッドと演算子を公開し、テンプレートで再利用可能な実装にできます。単に基本型をクラスに入れるだけではなく意味のある不変条件を表現すると価値があります。

## 例：非負の IntWrapper

```cpp
#include <iostream>
#include <stdexcept>
#include <limits>

class IntWrapper {
    int value = 0;
public:
    explicit IntWrapper(int val = 0) { setValue(val); }

    void setValue(int val) {
        if (val < 0) throw std::invalid_argument("Value cannot be negative!");
        value = val;
    }
    int getValue() const { return value; }

    IntWrapper operator+(const IntWrapper& other) const {
        if (other.value > std::numeric_limits<int>::max() - value)
            throw std::overflow_error("Addition overflow");
        return IntWrapper(value + other.value);
    }

    friend std::ostream& operator<<(std::ostream& os, const IntWrapper& obj) {
        return os << obj.value;
    }

    friend std::istream& operator>>(std::istream& is, IntWrapper& obj) {
        int candidate;
        if (is >> candidate) {
            if (candidate < 0) is.setstate(std::ios::failbit);
            else obj.setValue(candidate);
        }
        return is;
    }
};

int main() {
    try {
        IntWrapper a(10), b;
        b.setValue(20);
        auto c = a + b;
        std::cout << a << ", " << b << ", " << c << '\n';
        IntWrapper d;
        std::cout << "Enter a nonnegative value: ";
        if (std::cin >> d) std::cout << d << '\n';
        else std::cerr << "Invalid input\n";
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
    }
}
```

元のラッパーは setValue のみを検証し、直接構築やストリーム入力で負の不正状態が生じ得ました。改良版は構築時の検証、加算前のオーバーフロー検査、一時変数への入力を行います。不正入力は failbit を設定しオブジェクトを変更しません。

入力前の期待表示は 10、20、30 です。42、−1、数値でない入力を試すと、最後の二つは不正値を保持せず失敗します。int の最大値における加算もテストしてください。

## 実務設計

- 意図しない暗黙変換を避けるなら変換コンストラクタを explicit にします。
- 構築、代入、変更、デシリアライズのあらゆる経路で不変条件を保持します。
- + は新しい値を返し、ストリーム抽出はストリーム状態で失敗を伝えるなど通常の演算子契約を守ります。
- 資源ラッパーなら RAII を使ってコピー・ムーブ所有権を定義するか、既存のスマートハンドルに任せます。
- ラッパーが常に無料とは考えず計測します。小さな抽象化は最適化されても、動的確保や間接参照が残る場合があります。
