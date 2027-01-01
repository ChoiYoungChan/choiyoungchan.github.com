---
layout: single
lang: ja
locale: ja-JP
title: "標準 C++ のインターフェース：純粋仮想関数と多態性"
excerpt: "抽象基底クラスで振る舞いの契約を定義・実装します。"
description: "抽象基底クラスで振る舞いの契約を定義・実装します。"
permalink: /ja/cpp/interface/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-08
last_modified_at: 2027-01-01
---

## インターフェースとは

インターフェースは実装者が提供すべき操作シグネチャの集合に名前を付けたものです。C# や Java には専用宣言があります。標準 C++ では純粋仮想関数を持つ抽象基底クラスを用います。元の例の __interface は Microsoft 固有の拡張であり移植可能な標準 C++ ではありません。

対応する言語機能については [C# インターフェース](https://choiyoungchan.github.io/c%20sharp/interface/) を参照してください。

## 移植可能な実装

```cpp
#include <iostream>

struct ITest {
    virtual ~ITest() = default;
    virtual void ShowText() const = 0;
};

struct TestCpp : ITest {
    void ShowText() const override {
        std::cout << "Test Interface in C++\n";
    }
};

struct MainTest {
    void ShowInfo(const ITest& test) const { test.ShowText(); }
};

int main() {
    MainTest mainTest;
    TestCpp testCpp;
    mainTest.ShowInfo(testCpp);
}
```

ITest は = 0 で純粋仮想関数 ShowText を宣言します。TestCpp はこれを実装し、override によりシグネチャの一致をコンパイラで確認します。MainTest は具象型に依存せず const 参照でインターフェースを利用します。期待出力：

    Test Interface in C++

抽象クラス自体は生成できません。同じ利用側に複数の実装を渡せるため、テスト用の偽物を差し替える単体テストにも役立ちます。

## 所有権とアクセス

参照は呼び出し中に null ではない非所有アクセスを示します。null 許容やポインタの意味が必要な時だけポインタを使い、null を検査します。基底ポインタで派生オブジェクトを所有する場合、仮想デストラクタは正しい破棄を保証します。契約上必要でないデータや異なる操作をインターフェースに追加しないようにします。
