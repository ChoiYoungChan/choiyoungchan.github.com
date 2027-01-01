---
layout: single
lang: ja
locale: ja-JP
title: "C++ スマートポインタ：unique_ptr、shared_ptr、weak_ptr"
excerpt: "RAII で排他的所有権、共有寿命、非所有の観察を管理します。"
description: "RAII で排他的所有権、共有寿命、非所有の観察を管理します。"
permalink: /ja/cpp/smart-pointer/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-13
last_modified_at: 2027-01-01
---

## スマートポインタとは

スマートポインタはポインタのように操作でき、所有権の契約により動的オブジェクトの解放を自動化するクラステンプレートです。C++ は明示的メモリ管理もできますが、標準コンテナやスマートポインタなどの RAII によって多くの手動 new/delete を回避できます。防げる解放漏れはその所有権契約の範囲に限られます。

## shared_ptr

shared_ptr は共有所有者です。コピーで強参照カウントが増え、破棄・reset で減ります。最後の強所有者がなくなると管理オブジェクトが破棄されますが、制御ブロックは残ることがあります。main 終了自体が条件ではなく、循環参照があると寿命が終わらない場合があります。make_shared はオブジェクトを生成し所有者を返し、通常はオブジェクトと制御ブロックの確保をまとめます。

## unique_ptr

unique_ptr は排他的な所有権を表します。コピーは不可ですがムーブで移譲できます。非所有の生ポインタによる観察は可能です。C++14 の make_unique で安全に生成し、ムーブ後の元ポインタは空になります。単一所有者の場合はこれを基本とします。

## weak_ptr

weak_ptr は shared_ptr の管理オブジェクトを所有せず観察します。まだ生存していれば lock() で一時的な共有所有者が得られ、空でないことを確認します。親が子を所有し、子は親を観察する構造などで所有権の循環を断ち切れます。

## 完全な例

```cpp
#include <cassert>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

struct TestCpp {
    std::vector<int> data = std::vector<int>(100);
    TestCpp() { std::cout << "created\n"; }
    ~TestCpp() { std::cout << "released\n"; }
    void some() { std::cout << "use like a pointer\n"; }
};

int main() {
    auto a = std::make_shared<int>(15);
    auto b = std::make_shared<int>(13);
    auto s1 = std::make_shared<std::string>("shared_ptr");
    auto s2 = std::make_shared<std::string>("Test");
    std::cout << *a << " : " << *b << '\n';
    std::cout << *s1 << " : " << *s2 << '\n';

    {
        auto owner = std::make_unique<TestCpp>();
        owner->some();
        auto moved = std::move(owner);
        assert(!owner);
    }

    auto shared = std::make_shared<std::string>("weak_ptr Test");
    std::weak_ptr<std::string> observer = shared;
    assert(shared.use_count() == 1);
    if (auto current = observer.lock()) {
        assert(shared.use_count() == 2);
        std::cout << *current << '\n';
    }
    shared.reset();
    assert(!observer.lock());
}
```

数値・文字列の組が表示されます。unique_ptr で管理するオブジェクトの生成と破棄によってスコープ離脱時の解放を確認し、配列領域は生の new[]/delete[] の代わりに vector で管理します。weak_ptr の観察自体は強参照カウントを増やしません。lock 中は 2、終了後は 1、reset 後は取得失敗となります。

## 所有権の選択と注意点

| 用途 | 型 |
| --- | --- |
| 単一所有 | unique_ptr |
| 実際に寿命を共有 | shared_ptr |
| 共有オブジェクトを観察 | weak_ptr |
| 生存を保証された非所有アクセス | 参照または生ポインタ |

同じ生ポインタから独立した shared_ptr を二つ作ると二重解放し得ます。既存 shared_ptr をコピーして制御ブロックを共有します。参照カウントがスレッド安全でも管理対象のオブジェクト自体が自動的にスレッド安全になるわけではありません。

[参考：C++ Core Guidelines、資源管理](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-resource)
