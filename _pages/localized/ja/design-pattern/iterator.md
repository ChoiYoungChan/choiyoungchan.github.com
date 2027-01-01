---
layout: single
lang: ja
locale: ja-JP
title: "C++ Iteratorパターン：内部表現を隠してコレクションを走査する"
excerpt: "コレクションの走査、Iteratorインターフェース、メモリ所有権、終端処理を解説します。"
description: "コレクションの走査、Iteratorインターフェース、メモリ所有権、終端処理を解説します。"
permalink: /ja/design-pattern/iterator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-29
last_modified_at: 2027-01-01 23:00:00 +0900
---

## 概念

Iteratorはコレクションの内部格納方式を公開せず順次アクセスを可能にします。C++標準のvector、map、listのイテレータが身近な例です。配列でも走査でき、連結リストでは統一されたインターフェースの有用性が特に明確です。

## 理由と制約

集合クラスの凝集度を高め、走査を簡潔にしてカプセル化を保ちます。ただし可変な内部表現を公開したり無効化されたIteratorを使ったりすると破綻します。動的に生成するIteratorの所有者を明確にします。

## 構造

![IteratorとAggregateのインターフェースと具体実装を示すUML](https://user-images.githubusercontent.com/40765022/153753719-ec44a107-2196-4cca-88a9-d7b71f16fd5d.jpg)

*出典：[Wikipedia Iterator pattern](https://ko.wikipedia.org/wiki/%EB%B0%98%EB%B3%B5%EC%9E%90_%ED%8C%A8%ED%84%B4)。*

AggregateがIteratorを提供し、Iteratorは現在位置とfirst・next・current・done操作を保持します。このサンプルはvectorのコピーを所有し、ライブビューではありません。

## C++実装例

```cpp
#include <iostream>
#include <vector>
#include <memory>
#include <stdexcept>

// Iterator インターフェース
class Iterator{
public:
    virtual ~Iterator() {}
    virtual void First() = 0;
    virtual void Next() = 0;
    virtual bool IsDone() const = 0;
    virtual int CurrentItem() const = 0;
};

// Concrete Iteratorクラス
class ConcreteIterator : public Iterator {
private:
    std::vector<int> collection_;
    std::size_t current_index_ = 0;

public:
    ConcreteIterator(const std::vector<int>& collection) : collection_(collection) {}

    void First() override {
        current_index_ = 0;
    }

    void Next() override {
        current_index_++;
    }

    bool IsDone() const override {
        return current_index_ >= collection_.size();
    }

    int CurrentItem() const override {
        if (IsDone()) {
            throw std::out_of_range("iterator exhausted");
        }
        return collection_[current_index_];
    }
};

// Aggregate インターフェース
class Aggregate {
public:
    virtual ~Aggregate() {}
    virtual std::unique_ptr<Iterator> CreateIterator() = 0;
};

// Concrete Aggregateクラス
class ConcreteAggregate : public Aggregate {
private:
    std::vector<int> collection_;

public:
    ConcreteAggregate(const std::vector<int>& collection) : collection_(collection) {}

    std::unique_ptr<Iterator> CreateIterator() override {
        return std::make_unique<ConcreteIterator>(collection_);
    }
};

int main() {
    std::vector<int> numbers = {1, 2, 3, 4, 5};
    ConcreteAggregate aggregate(numbers);
    auto iterator = aggregate.CreateIterator();

    for (iterator->First(); !iterator->IsDone(); iterator->Next()) {
        std::cout << iterator->CurrentItem() << " ";
    }
    std::cout << std::endl;


    return 0;
}
```

unique_ptrによる自動解放を追加し、終端でCurrentItemを呼ぶと正当な要素にもなり得る-1を返す代わりに例外を送出します。C++14以降でコンパイルします。

## 練習

空コレクション、終端までの走査、終端の読込時の例外を検証します。標準コンテナのIteratorは実データを参照することが多く、挿入・削除による無効化条件が異なります。コピーコストを許容できる場合にスナップショット走査を選びます。
