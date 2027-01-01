---
layout: single
lang: ja
locale: ja-JP
title: "C++デザインパターンの抽象化：抽象クラス、インターフェース、合成"
excerpt: "設計原理としての抽象化、関連パターン、長所・短所、仮想ディスパッチを学びます。"
description: "設計原理としての抽象化、関連パターン、長所・短所、仮想ディスパッチを学びます。"
permalink: /ja/design-pattern/abstract/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-07-23
last_modified_at: 2027-01-01 23:00:00 +0900
---

## 抽象化とは

「Abstract Pattern」は厳密に定義された標準パターン名ではありません。抽象化はオブジェクト指向設計の中心概念であり、必要な振る舞いに集中して不要な実装詳細を隠します。

C++の抽象クラスには純粋仮想の最終オーバーライダーがあり直接インスタンス化できません。実装済みメソッドやデータも持てます。C++のインターフェースは慣例的に純粋仮想操作と仮想デストラクタを持つクラスとして表現します。他言語のinterface構文には独自の規則があります。

## 関連パターン

- Abstract Factory：共通契約から関連する製品群を生成。
- Factory Method：サブクラスやオーバーライドへ生成を委譲。
- Template Method：アルゴリズムの骨格を定義し、一部をサブクラスで実装。
- Strategy：交換可能なアルゴリズムを共通契約でカプセル化。

## 利点と制約

抽象への依存は柔軟性、再利用性、可読性、保守性を高めます。過剰な抽象化は間接層とデバッグ負荷を増やします。動的仮想ディスパッチのコストは計測して判断します。基底契約の変更は全実装に影響する可能性があるため、継承が不要なら合成を優先します。

## C++実装例

```cpp
#include <iostream>

class Shape { // 抽象クラス
public:
    virtual void draw() = 0; // 純粋仮想関数（抽象メソッド）
    virtual ~Shape() = default; // 多態的な削除のための仮想デストラクタ
};

class Circle : public Shape {
public:
    void draw() override {
        std::cout << "Drawing a circle\n";
    }
};

class Square : public Shape {
public:
    void draw() override {
        std::cout << "Drawing a square\n";
    }
};

int main() {
    // Shape shape; // 抽象クラスはインスタンス化できない。
    Shape* circle = new Circle();
    Shape* square = new Square();

    circle->draw(); // Drawing a circle
    square->draw(); // Drawing a square

    delete circle;
    delete square;

    return 0;
}
```

CircleとSquareはShapeが定義したdraw契約を実装します。基底ポインタから派生オブジェクトを削除するには基底の仮想デストラクタ（または正しい削除を保証する所有方式）が必要です。現代C++では所有にunique_ptr<Shape>を利用するとよいでしょう。

## 練習

Shape利用側のコードを変更せず図形を追加します。インターフェース経由の動作をテストし、独立した別実装や変化が不要なら抽象化に実際の価値があるか再評価します。
