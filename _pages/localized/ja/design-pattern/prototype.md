---
layout: single
lang: ja
locale: ja-JP
title: "C++ Prototypeパターン：ポリモーフィックな複製と所有権"
excerpt: "既存Prototypeの複製、コピーの意味、RAIIによる所有権管理を解説します。"
description: "既存Prototypeの複製、コピーの意味、RAIIによる所有権管理を解説します。"
permalink: /ja/design-pattern/prototype/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-10-15
last_modified_at: 2027-01-01 23:08:00 +0900
---

## Prototypeの概念

Prototypeは既に構成したオブジェクトを複製して新しいオブジェクトを生成し、クライアントが具体クラスを最初から構築する必要を減らします。セットアップが複雑な場合や実行時に具体型を選択する場合に便利です。複製がコンストラクタより常に高速とは限らず、初期化とコピーのコストを測定します。

## 構成要素と動作

Prototypeはclone()などの複製契約を定義し、ConcretePrototypeは具体的な実装を提供します。クライアントはPrototypeを保持しclone()で新しいオブジェクトを得ます。浅いコピーと深いコピーの意味を定義し、どの状態を複製し、どの資源を共有するか明確にします。

## 長所と短所

生成詳細を隠し、実行時の型選択に対応し、一般的なクライアントを変更せず追加できます。一方、複雑な資源の所有権、循環参照グラフ、クラス階層ではコピーが難しくなります。契約が許さない限り識別子、オープンしたハンドル、可変な共有状態を無意識に複製しないようにします。

## C++実装例

```cpp
#include <iostream>
#include <string>
#include <memory>

class Shape { // Prototypeインターフェース
public:
    virtual ~Shape() {}
    virtual std::unique_ptr<Shape> clone() const = 0;
    virtual void draw() = 0;
};

class Rectangle : public Shape { // 具体Prototype
private:
    int width_;
    int height_;

public:
    Rectangle(int width, int height) : width_(width), height_(height) {}
    Rectangle(const Rectangle& other) : width_(other.width_), height_(other.height_) { // コピーコンストラクタ（値フィールド）
        std::cout << "Rectangle copy constructor called" << std::endl;
    }
    ~Rectangle(){
        std::cout << "Rectangle destructor called" << std::endl;
    }

    std::unique_ptr<Shape> clone() const override {
        return std::make_unique<Rectangle>(*this); // 値フィールドをコピーして複製
    }

    void draw() override {
        std::cout << "Drawing a rectangle with width " << width_ << " and height " << height_ << std::endl;
    }
};

class Circle : public Shape { // 別の具体Prototype
private:
    int radius_;

public:
    Circle(int radius) : radius_(radius) {}
    Circle(const Circle& other) : radius_(other.radius_) { // コピーコンストラクタ（値フィールド）
        std::cout << "Circle copy constructor called" << std::endl;
    }
    ~Circle(){
        std::cout << "Circle destructor called" << std::endl;
    }
    std::unique_ptr<Shape> clone() const override {
        return std::make_unique<Circle>(*this); // 値フィールドをコピーして複製
    }

    void draw() override {
        std::cout << "Drawing a circle with radius " << radius_ << std::endl;
    }
};

int main() {
    auto rect = std::make_unique<Rectangle>(10, 20);
    auto rectClone = rect->clone();
    rectClone->draw(); // Drawing a rectangle with width 10 and height 20
    std::cout << std::endl;

    auto circle = std::make_unique<Circle>(5);
    auto circleClone = circle->clone();
    circleClone->draw(); // Drawing a circle with radius 5

    return 0;
}
```

clone() constからunique_ptr<Shape>を返すよう改善し、手動deleteなしに独立した所有権を表します。例のスカラー値は値コピーで十分なので深いコピーアルゴリズムは不要です。動的資源を所有する具体クラスでは意図するコピー契約を明示します。

## 練習

C++14以降でコンパイルし、各図形を複製して具体型の動作を確認します。拡張例で原型の可変フィールドを変更し複製が契約どおり動くか確認します。不変な大きな資源を共有するなら変更がオブジェクト間に漏れないことをテストします。
