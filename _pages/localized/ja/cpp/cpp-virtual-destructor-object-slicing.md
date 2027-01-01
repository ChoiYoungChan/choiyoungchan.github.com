---
layout: single
lang: ja
locale: ja-JP
title: "C++ 仮想デストラクタとオブジェクトスライシング：多態性を維持する"
excerpt: "基底型ポインタからの削除、スライシング、unique_ptr コンテナを検証します。"
description: "基底型ポインタからの削除、スライシング、unique_ptr コンテナを検証します。"
permalink: /ja/cpp/cpp-virtual-destructor-object-slicing/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:04:57 +0900
last_modified_at: 2027-01-01
---

## 基底型を通して派生オブジェクトを扱う場合

オブジェクト指向 C++ では共通インターフェースを通じて複数の派生型を扱います。動的型と実際の保存・削除方法を混同すると、派生型の動作が失われたり不正に破棄されたりします。

## 1. 仮想関数と破棄

```cpp
#include <iostream>
#include <memory>

struct Task {
    virtual ~Task() = default;
    virtual void run() const = 0;
};

struct ReportTask : Task {
    ~ReportTask() override {
        std::cout << "ReportTask destroyed\n";
    }

    void run() const override {
        std::cout << "report\n";
    }
};

int main() {
    std::unique_ptr<Task> task = std::make_unique<ReportTask>();
    task->run();
}
```

unique_ptr<Task> の破棄は Task ポインタを通じた削除経路を用います。仮想デストラクタがあるので派生型のデストラクタの後に基底型のデストラクタが正しく実行されます。期待される出力は "report" と "ReportTask destroyed" です。

通常の delete 契約では、仮想デストラクタを持たない基底型ポインタから派生オブジェクトを削除すると未定義動作です。スマートポインタを使用するだけで削除の契約が修正されるわけではありません。

## 2. オブジェクトスライシング

```cpp
#include <cassert>
#include <string_view>

struct Base {
    virtual ~Base() = default;
    virtual std::string_view kind() const { return "base"; }
};
struct Derived : Base {
    std::string_view kind() const override { return "derived"; }
};

int main() {
    Derived d;
    Base sliced = d;
    const Base& ref = d;
    assert(sliced.kind() == "base");
    assert(ref.kind() == "derived");
}
```

この独立した例は抽象型ではない基底クラスを使います。d を sliced に値コピーすると基底部分だけが初期化され、実体は Base となります。これに対して d への参照では元の動的型に応じた仮想関数が呼ばれます。したがって最初の assert では base、二番目では derived が得られます。

## 3. 多態的なコンテナ

最初の例の Task と ReportTask、および vector ヘッダを用います。

```cpp
std::vector<std::unique_ptr<Task>> tasks;
tasks.push_back(std::make_unique<ReportTask>());
for (const auto& task : tasks) task->run();
```

コレクションが所有権を持たなければ、外部で寿命が保証される参照・ポインタも選択できます。shared_ptr は複数の所有者で寿命を共有する必要がある場合にのみ適しています。仮想関数を持つ基底クラスで基底ポインタからの削除を禁止する場合は、protected な非仮想デストラクタを検討します。アクセス可能性と設計された削除経路が一致する必要があります。

## 4. 検証

- 派生型の run とデストラクタをログやテストカウンタで確認します。
- 値渡しでスライシングが生じないか確認し、非所有の多態的アクセスには Base& や const Base& を優先します。
- コンテナの削除とムーブで各オブジェクトが一度だけ破棄されることをテストします。
- AddressSanitizer とコンパイラ警告を活用しつつ、寿命の設計を診断だけに依存しないようにします。

## 参考資料

- [C++ Working Draft: Destructors](https://eel.is/c++draft/class.dtor)
- [C++ Working Draft: Delete expression](https://eel.is/c++draft/expr.delete)
- [C++ Core Guidelines: hierarchies and destructors](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#c35-a-base-class-destructor-should-be-either-public-and-virtual-or-protected-and-non-virtual)
