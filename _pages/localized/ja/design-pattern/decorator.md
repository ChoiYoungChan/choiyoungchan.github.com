---
layout: single
lang: ja
locale: ja-JP
title: "C++ Decoratorパターン：ラッパーの組み合わせで機能を追加する"
excerpt: "ComponentとDecoratorの責務、チェーン、長所・短所、所有権の安全な実装を解説します。"
description: "ComponentとDecoratorの責務、チェーン、長所・短所、所有権の安全な実装を解説します。"
permalink: /ja/design-pattern/decorator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-02-13
last_modified_at: 2027-01-01 23:00:00 +0900
---

## 概念

Decoratorはコンポーネントのコードを変更せず、その前後に振る舞いを追加する構造パターンです。複数のラッパーをチェーンにして機能を組み合わせます。

![Component・ConcreteComponent・Decorator・ConcreteDecoratorのUML](https://user-images.githubusercontent.com/40765022/153752435-cadf59ac-f5d0-4a7e-848b-f9edf16daa7c.png)

*出典：[Wikipedia Decorator pattern](https://en.wikipedia.org/wiki/Decorator_pattern)。*

## 構成要素

Componentは契約を定義し、ConcreteComponentは本来の処理を行います。Decoratorは同じインターフェースを実装して包むComponentを保持します。ConcreteDecoratorは自分の処理の前後にComponentを呼び、機能を追加します。

クライアントが基本コンポーネントを作成し、必要なDecoratorを選び、各ラッパーに前のComponentを渡します。同じインターフェースを保ちながら実行時に振る舞いを変えられます。

## 長所と短所

開放閉鎖原則、実行時の柔軟な合成、継承の組み合わせによるクラス爆発の回避、再利用と重複削減が利点です。多数の小クラスや長いチェーンは生成・順序の理解を複雑にします。

## C++コーヒーの例

```cpp
#include <iostream>
#include <string>
#include <memory>
#include <utility>

// Component インターフェース
class Coffee {
public:
    virtual ~Coffee() {}
    virtual std::string getDescription() const = 0;
    virtual double getCost() const = 0;
};

// ConcreteComponent: 基本のコーヒー
class SimpleCoffee : public Coffee {
public:
    std::string getDescription() const override {
        return "Simple Coffee";
    }
    double getCost() const override {
        return 1.0;
    }
};

// Decorator 抽象クラス
class CoffeeDecorator : public Coffee {
protected:
    std::unique_ptr<Coffee> coffee;
public:
    explicit CoffeeDecorator(std::unique_ptr<Coffee> coffee) : coffee(std::move(coffee)) {}
    std::string getDescription() const override {
        return coffee->getDescription();
    }
    double getCost() const override {
        return coffee->getCost();
    }
};

// ConcreteDecorator: ミルクを加える
class MilkDecorator : public CoffeeDecorator {
public:
    explicit MilkDecorator(std::unique_ptr<Coffee> coffee) : CoffeeDecorator(std::move(coffee)) {}
    std::string getDescription() const override {
        return CoffeeDecorator::getDescription() + ", Milk";
    }
    double getCost() const override {
        return CoffeeDecorator::getCost() + 0.5;
    }
};

// ConcreteDecorator: 砂糖を加える
class SugarDecorator : public CoffeeDecorator {
public:
    explicit SugarDecorator(std::unique_ptr<Coffee> coffee) : CoffeeDecorator(std::move(coffee)) {}
    std::string getDescription() const override {
        return CoffeeDecorator::getDescription() + ", Sugar";
    }
    double getCost() const override {
        return CoffeeDecorator::getCost() + 0.2;
    }
};

int main() {
    auto coffee = std::make_unique<SimpleCoffee>();
    std::cout << coffee->getDescription() << " Cost: $" << coffee->getCost() << std::endl;

    auto milkCoffee = std::make_unique<MilkDecorator>(std::move(coffee));
    std::cout << milkCoffee->getDescription() << " Cost: $" << milkCoffee->getCost() << std::endl;

    auto milkSugarCoffee = std::make_unique<SugarDecorator>(std::move(milkCoffee));
    std::cout << milkSugarCoffee->getDescription() << " Cost: $" << milkSugarCoffee->getCost() << std::endl;


    return 0;
}
```

改善版ではunique_ptrでチェーンの所有権を移し、外側のラッパーの破棄で全体を自動解放します。手動delete順序やダングリングポインタの問題を避け、生成ごとに前のオブジェクトを消費します。C++14以降でコンパイルします。

## 検証と応用

コーヒー$1.0、ミルク追加$1.5、砂糖追加$1.7が期待値です。説明と価格を別々に検証し、可換でない処理はラッパー順序もテストします。実際の金銭処理は浮動小数点近似でなく最小通貨単位の整数などを利用します。
