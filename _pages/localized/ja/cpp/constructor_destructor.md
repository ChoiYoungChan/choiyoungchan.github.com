---
layout: single
lang: ja
locale: ja-JP
title: "C++ のコンストラクタとデストラクタ：初期化と解放"
excerpt: "既定・オーバーロード・既定引数付きコンストラクタと破棄順序を学びます。"
description: "既定・オーバーロード・既定引数付きコンストラクタと破棄順序を学びます。"
permalink: /ja/cpp/constructor_destructor/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-13
last_modified_at: 2027-01-01
---

## コンストラクタとデストラクタ

コンストラクタはオブジェクトの初期化時に使う特殊メンバ関数です。クラス名と同じ名前で、void も含め戻り値型を持ちません。デストラクタは寿命終了時に動作し、名前は ~ClassName、通常の引数も戻り値型もありません。自動でどんな資源も回収する機構ではなく、生の資源の所有権は別に設計する必要があります。

## 構築の形式

既定コンストラクタは引数なしで呼べます。引数付きコンストラクタはシグネチャが曖昧でなければ既定版と共存できます。TestCpp() と TestCpp(std::string,int) は別シグネチャです。全引数に既定値を持つコンストラクタは既定構築にも使えます。この場合に引数なしの別関数を追加すると曖昧になり得るので避けます。

コンストラクタ本体での代入よりメンバ初期化リストを優先します。特に const、参照、既定構築できない型で重要です。メンバの初期化順はリストの記述順ではなく宣言順です。

## 既定引数付きの完全な例

```cpp
#include <iostream>
#include <string>
#include <utility>

class TestCpp {
public:
    TestCpp(std::string name = "TestCpp", int age = 22)
        : m_name(std::move(name)), m_age(age) {}
    ~TestCpp() {
        std::cout << "Destroy " << m_name << " : " << m_age << '\n';
    }
    void ShowInfo() const {
        std::cout << m_name << " : " << m_age << '\n';
    }
private:
    std::string m_name;
    int m_age;
};

int main() {
    TestCpp a;
    TestCpp b("Constructor");
    TestCpp c("Constructor", 23);
    a.ShowInfo();
    b.ShowInfo();
    c.ShowInfo();
}
```

情報表示は TestCpp : 22、Constructor : 22、Constructor : 23 の順です。スコープ離脱時には構築の逆順 c、b、a で破棄されます。元の例の同名局所変数の再宣言と int に NULL を代入する処理を修正しました。std::string が自身のメモリを管理するので破棄時に空文字列を代入する必要はありません。

標準メンバが資源を管理するなら Rule of Zero を優先します。基底ポインタから派生オブジェクトを削除する設計では仮想デストラクタを提供します。破棄は例外を投げない設計にし、構築中の例外では構築済みの部分オブジェクトが破棄されますが、構築が完成しなかったオブジェクト自身のデストラクタは実行されません。
