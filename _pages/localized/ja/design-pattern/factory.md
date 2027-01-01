---
layout: single
lang: ja
locale: ja-JP
title: "C++ Factoryパターン：Simple Factory、Factory Method、Abstract Factory"
excerpt: "生成処理とクライアントを分離し、Factoryの種類と生成物の所有権を比較します。"
description: "生成処理とクライアントを分離し、Factoryの種類と生成物の所有権を比較します。"
permalink: /ja/design-pattern/factory/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-15
last_modified_at: 2027-01-01 23:08:00 +0900
---

## 生成を独立した責務とする

Factory設計はオブジェクト生成をカプセル化し、クライアントが具体的な生成処理をハードコードせず製品インターフェースに依存できるようにします。Factory Methodは特に具体型の選択をサブクラスへ委譲します。

## 種類

- Simple Factory：関数またはクラスが条件や検索表で製品を選択。
- Factory Method：Creatorインターフェースが生成を宣言し、派生型が具体製品を提供。
- Abstract Factory：互換性のある製品群を共通契約で生成。

## 長所と短所

生成処理を再利用し、クライアントの結合度を下げ、Factory MethodやAbstract Factoryでは一般的な利用コードを変えず拡張できることがあります。Simple Factoryは新製品追加時に変更が必要なこともあります。クラスや間接処理が増えるため簡単な生成なら関数で十分な場合があります。

## 1. C++ Simple Factory

```cpp
#include <iostream>
#include <string>
#include <memory>

class Product { // 製品インターフェース
public:
    virtual ~Product() {}
    virtual void use() = 0;
};

class ConcreteProductA : public Product { // 具体製品A
public:
    void use() override {
        std::cout << "Using ConcreteProductA" << std::endl;
    }
};

class ConcreteProductB : public Product { // 具体製品B
public:
    void use() override {
        std::cout << "Using ConcreteProductB" << std::endl;
    }
};

class SimpleFactory { // Simple Factory
public:
    static std::unique_ptr<Product> createProduct(char type) {
        if (type == 'A') {
            return std::make_unique<ConcreteProductA>();
        } else if (type == 'B') {
            return std::make_unique<ConcreteProductB>();
        } else {
            return nullptr; // 不正な型
        }
    }
};

int main() {
    auto productA = SimpleFactory::createProduct('A');
    if (productA != nullptr) {
        productA->use(); // Using ConcreteProductA
    }

    auto productB = SimpleFactory::createProduct('B');
    if (productB != nullptr) {
        productB->use(); // Using ConcreteProductB
    }

    auto productC = SimpleFactory::createProduct('C'); // 不正な型
    if (productC == nullptr){
        std::cout << "Invalid product type" << std::endl;
    }

    return 0;
}
```

不正な型はnullptrを返し、利用前に確認します。unique_ptrで所有権を表し自動解放します。

## 2. C++ Factory Method

```cpp
#include <iostream>
#include <string>
#include <memory>

class Product { // 製品インターフェース
public:
    virtual ~Product() {}
    virtual void use() = 0;
};

class ConcreteProductA : public Product { // 具体製品A
public:
    void use() override {
        std::cout << "Using ConcreteProductA" << std::endl;
    }
};

class ConcreteProductB : public Product { // 具体製品B
public:
    void use() override {
        std::cout << "Using ConcreteProductB" << std::endl;
    }
};

class Creator { // Creatorインターフェース
public:
    virtual ~Creator() {}
    virtual std::unique_ptr<Product> createProduct() = 0;
    void someOperation() {
        auto product = this->createProduct();
        product->use();
    }
};

class ConcreteCreatorA : public Creator { // 具体Creator A
public:
    std::unique_ptr<Product> createProduct() override {
        return std::make_unique<ConcreteProductA>();
    }
};

class ConcreteCreatorB : public Creator { // 具体Creator B
public:
    std::unique_ptr<Product> createProduct() override {
        return std::make_unique<ConcreteProductB>();
    }
};

int main() {
    auto creatorA = std::make_unique<ConcreteCreatorA>();
    creatorA->someOperation(); // Using ConcreteProductA

    auto creatorB = std::make_unique<ConcreteCreatorB>();
    creatorB->someOperation(); // Using ConcreteProductB

    return 0;
}
```

Creatorの共通someOperation()は具体派生型へ生成を委譲し、製品インターフェースを利用します。

## 3. Abstract Factoryと選択基準

GUIでウィンドウ、ボタン、メニューなど同系統の製品が必要ならAbstract Factoryが互換製品群を生成し、系統選択を一箇所にまとめます。生成する一種類だけが変化するならFactory Method、少数の固定型ならSimple Factoryで十分です。

## 練習

各例を別プログラムとしてC++14以降でコンパイルします。Simple FactoryでA、B、不正なCをテストします。Creatorを一つ追加し、共通someOperation()が変更不要か確認します。生成失敗の契約と戻り値の所有者を明示します。
