---
layout: single
lang: ja
locale: ja-JP
title: "C++ の Flyweight パターン：不変の内部状態を共有する"
excerpt: "再利用可能な内部状態と個別状態を分離し、ファクトリで共有します。"
description: "再利用可能な内部状態と個別状態を分離し、ファクトリで共有します。"
permalink: /ja/design-pattern/flyweight/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-15
last_modified_at: 2027-01-01
---

## Flyweight パターンとは

多数の似た論理オブジェクトが状態の一部を共有できる場合、共通データを共有することでメモリ消費を減らす構造パターンです。文書の複数文字で共通フォント定義を利用するように、ページ内の位置ごとに同じ定義をコピーする必要はありません。

二種類の状態が重要です。

- 内部状態（intrinsic）：同じキーのオブジェクトで再利用可能で、理想的には不変。グリフの書体、サイズ、スタイルなどを共有キーにできます。
- 外部状態（extrinsic）：各クライアント・用途に固有であり、描画位置や個別描画オプションなど操作時に渡します。

内部キーが異なれば別の Flyweight になり、全オブジェクトが同一状態を持つわけではありません。

## 構成と動作

Flyweight インターフェースは外部データを受け取る操作を定義します。具体的な Flyweight は再利用可能な内部データを持ちます。ファクトリは内部キーで検索し、既存オブジェクトを返すか生成します。クライアントは参照を保持して自身の外部状態を渡します。共有できない状態のオブジェクトは別実装にできます。

## 文字描画例

```cpp
#include <iostream>
#include <map>
#include <memory>
#include <cassert>

class Character {
public:
    virtual ~Character() = default;
    virtual void Draw(int x, int y) const = 0;
};

class ConcreteCharacter final : public Character {
    const char value_;
public:
    explicit ConcreteCharacter(char value) : value_(value) {}
    void Draw(int x, int y) const override {
        std::cout << "Character: " << value_
                  << " at (" << x << ", " << y << ")\n";
    }
};

class CharacterFactory {
    std::map<char, std::shared_ptr<const Character>> cache_;
public:
    std::shared_ptr<const Character> GetCharacter(char value) {
        auto found = cache_.find(value);
        if (found != cache_.end()) return found->second;
        auto ch = std::make_shared<ConcreteCharacter>(value);
        cache_.emplace(value, ch);
        return ch;
    }
};

int main() {
    CharacterFactory factory;
    auto a1 = factory.GetCharacter('A');
    auto a2 = factory.GetCharacter('A');
    auto b = factory.GetCharacter('B');
    assert(a1 == a2 && a1 != b);
    a1->Draw(10,20);
    a2->Draw(20,20);
    b->Draw(30,20);
}
```

ファクトリは不変の文字のキャッシュを保持します。A の二回の要求は同じ実体を返し、B は別の実体です。A が (10,20)、A が (20,20)、B が (30,20) に描画されます。std::shared_ptr<const Character> は寿命契約と読み取り専用の共有型を明示し、元の手動ポインタキャッシュとは異なり、ファクトリのコピーによる二重解放を避けます。ファクトリが必ずクライアントより長寿命なら unique_ptr キャッシュと借用参照も適切です。

## 長所と費用

数千個の共通データを共有すれば保存容量や確保回数を節約できます。一方、検索、共有所有権、キャッシュ保持、キー生成、構造の複雑化などの費用があります。共有可変データはクライアント間に予期しない変更をもたらすため、不変定義を優先します。キー集合が増加するなら削除方針や weak_ptr キャッシュを検討し、ファクトリへの並行アクセスでは同期が必要です。

## 用途と評価

テキストエディタのグリフ記述、ゲームの木や草のメッシュ・マテリアル、キャラクターエディタの衣装定義などで再利用できます。個別の変換や色は外部状態です。概算は N 個分の個別領域 + K 個分の共有領域（K はユニークキー数）にハンドルやマップの費用を加え、両状態を N 回コピーする場合と比較します。同一キーの再利用、異なるキー、異なる位置、利用時の寿命を確認しましょう。
