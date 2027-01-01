---
layout: single
lang: ja
locale: ja-JP
title: "C++ Strategyパターン：実行時にアルゴリズムを交換する"
excerpt: "Strategyインターフェース、Contextへの委譲、ソート例、実行時の所有権を学びます。"
description: "Strategyインターフェース、Contextへの委譲、ソート例、実行時の所有権を学びます。"
permalink: /ja/design-pattern/stratigy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-15
last_modified_at: 2027-01-01 23:08:00 +0900
---

## Strategyの概念

Strategyは同一目的の複数アルゴリズムを共通契約で包む振る舞いパターンです。距離や状況に合わせて交通手段を選ぶように、実行時に適切な実装を選択します。

## 構成要素と動作

ContextはStrategyを保持して動作を委譲します。Strategyはアルゴリズムのインターフェースを定義し、Concrete Strategyが具体的な動作を提供します。クライアントはContextを生成しStrategyを選び、Contextを呼び、状況の変化に応じてStrategyを交換します。

## 長所と短所

アルゴリズムを分けるとテスト、交換、拡張が容易になります。契約が安定していればContextの変更なしに拡張でき、開放閉鎖原則に合います。一方、クライアントまたは選択方針が適切なStrategyを知る必要があり、多数の小クラスは管理を複雑にします。

## C++ソートの例

```cpp
#include <iostream>
#include <vector>
#include <algorithm>
#include <memory>
#include <utility>

// Strategyインターフェース
class SortStrategy {
public:
    virtual void Sort(std::vector<int>& data) = 0;
    virtual ~SortStrategy() {}
};

// 具体Strategy：バブルソート
class BubbleSort : public SortStrategy {
public:
    void Sort(std::vector<int>& data) override {
        std::cout << "Using Bubble Sort" << std::endl;
        // バブルソート（簡略版）
        for (std::size_t i = 0; i + 1 < data.size(); ++i) {
            for (std::size_t j = 0; j + 1 < data.size() - i; ++j) {
                if (data[j] > data[j + 1]) {
                    std::swap(data[j], data[j + 1]);
                }
            }
        }
    }
};

// 具体Strategy：std::sort
class StdSort : public SortStrategy {
public:
    void Sort(std::vector<int>& data) override {
        std::cout << "Using std::sort" << std::endl;
        std::sort(data.begin(), data.end());
    }
};

// Context
class Sorter {
private:
    std::unique_ptr<SortStrategy> strategy_;
public:
    explicit Sorter(std::unique_ptr<SortStrategy> strategy) : strategy_(std::move(strategy)) {}

    void SetStrategy(std::unique_ptr<SortStrategy> strategy) {
        strategy_ = std::move(strategy);
    }

    void SortData(std::vector<int>& data) {
        strategy_->Sort(data);
    }

};

int main() {
    std::vector<int> data = {5, 2, 8, 1, 9, 4};

    // バブルソートを使用
    Sorter sorter(std::make_unique<BubbleSort>());
    sorter.SortData(data);

    for (int val : data) std::cout << val << " ";
    std::cout << std::endl;

    data = {5, 2, 8, 1, 9, 4}; // データの初期化

    // std::sortを使用
    sorter.SetStrategy(std::make_unique<StdSort>());
    sorter.SortData(data);

    for (int val : data) std::cout << val << " ";
    std::cout << std::endl;

    return 0;
}
```

改善版ではunique_ptrで所有権を管理し、ポインタの浅いコピーや交換時の手動解放問題を避けます。BubbleSortは空入力にも安全な符号なしループ境界に修正しました。通常のソートはstd::sortが適します。Contextは非nullのStrategyを前提とし、nullが渡り得るならコンストラクタ・setterで検証します。

## 検証

C++14以降でコンパイルし、どちらも1 2 4 5 8 9を返すことを確認します。空、単一、重複、逆順をテストします。O(n²)のバブルソートとstd::sortを計測し、アルゴリズム選択で出力契約が変わらないか確認します。簡単な場合はクラス階層より関数や呼び出し可能オブジェクトで軽量に実装できます。
