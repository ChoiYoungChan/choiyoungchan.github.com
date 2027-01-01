---
layout: single
lang: ja
locale: ja-JP
title: "C++ のネストクラス：スコープ、アクセス制御、修飾名"
excerpt: "補助型をクラス内にまとめ、public と private の違いを理解します。"
description: "補助型をクラス内にまとめ、public と private の違いを理解します。"
permalink: /ja/cpp/nested-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-22
last_modified_at: 2027-01-01
---

## ネストクラスとは

他のクラスの内部で宣言するクラスです。名前は外側クラスのスコープに属するため、論理的に関連する型をまとめられます。public な入れ子型は外から修飾名で利用でき、private な型は通常内部実装を表します。

関連記事：[C# のネストクラス](https://choiyoungchan.github.io/c%20sharp/nested-class/)。

## 動作する例

```cpp
#include <iostream>

class TestCpp {
public:
    class TestInnerClass {
    public:
        void ShowText() const { std::cout << "Inner Class test\n"; }
    };

    void ShowTextData() const { inner.ShowText(); }

private:
    TestInnerClass inner;
};

int main() {
    TestCpp outer;
    outer.ShowTextData();

    // TestInnerClass local; // Error: unqualified name
    TestCpp::TestInnerClass local;
    local.ShowText();
}
```

TestCpp 内では TestInnerClass をそのまま使えます。main で単独の TestInnerClass と書いても通常の非修飾名探索では見つかりません。public なので TestCpp::TestInnerClass と修飾すれば生成できます。この例は "Inner Class test" を二回表示します。元の記事の不完全なクラス断片は完全な宣言に修正しました。

## アクセスとオブジェクト寿命

ネストクラスは通常のアクセス規則に従い外側クラスの名前や private メンバにもアクセスできますが、外側クラスのインスタンスを暗黙に保持するわけではありません。非 static メンバを使うなら実体への参照・ポインタを受け取ります。逆方向に、外側クラスがネストクラスの private メンバに特別なアクセス権を得るわけではありません。

外側 API に密接に関係するイテレータ、設定構造体、補助クラスなどに適しています。独立して広く再利用される型は名前空間スコープに置く方が自然です。
