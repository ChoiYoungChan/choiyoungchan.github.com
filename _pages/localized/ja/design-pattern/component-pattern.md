---
layout: single
lang: ja
locale: ja-JP
title: "C++ の Component パターン：再利用可能な要素でエンティティを構成する"
excerpt: "固定的な継承の代わりに変換・物理コンポーネントを組み合わせて構築します。"
description: "固定的な継承の代わりに変換・物理コンポーネントを組み合わせて構築します。"
permalink: /ja/design-pattern/component-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-02-15
last_modified_at: 2027-01-01
---

## Component パターンとは

可能な能力の組合せごとに固定的な継承階層を作るのではなく、小さなモジュールを合成してオブジェクトを構築するパターンです。Unity の GameObject + Component や Unreal Engine の Actor + Component などのゲームエンジンで広く利用され、一般のモジュール型ソフトウェアにも応用できます。

責務を分離すると結合を弱められ、振る舞いの組合せ・型を越えた再利用が容易になります。各コンポーネントが明確な責務を持てば単一責任原則にもつながります。

## 構成と設計

- Entity：プレイヤー、敵、飛翔物など個別オブジェクトを識別し、関連コンポーネントを保持します。
- Component：Transform、Physics、Render など特定のデータまたは振る舞いを担当します。
- Component Manager/System：必要に応じ全エンティティから同種コンポーネントを更新・検索します。

合成は能力の組合せごとに継承するより柔軟です。ただしコンポーネント間の依存（物理が変換を必要とし、描画が両者を使うなど）はあり得ます。完全に独立するとは仮定せず、依存関係を明示します。

## C++ の例

```cpp
#include <iostream>
#include <memory>
#include <vector>

class Component {
public:
    virtual ~Component() = default;
    virtual void Update() = 0;
};

class TransformComponent final : public Component {
    float x_, y_;
public:
    TransformComponent(float x = 0, float y = 0) : x_(x), y_(y) {}
    void Update() override {
        std::cout << "Transform update: (" << x_ << ", " << y_ << ")\n";
    }
};

class PhysicsComponent final : public Component {
    float velocity_;
public:
    explicit PhysicsComponent(float velocity = 0) : velocity_(velocity) {}
    void Update() override {
        std::cout << "Physics update: velocity " << velocity_ << '\n';
    }
};

class Entity {
    std::vector<std::unique_ptr<Component>> components_;
public:
    void AddComponent(std::unique_ptr<Component> component) {
        if (component) components_.push_back(std::move(component));
    }

    void Update() {
        for (auto& component : components_) component->Update();
    }
};

int main() {
    Entity player;
    player.AddComponent(std::make_unique<TransformComponent>(10,20));
    player.AddComponent(std::make_unique<PhysicsComponent>(5));
    player.Update();
}
```

プレイヤーは二つのコンポーネントを所有し、登録順に Update を委譲します。期待出力：

    Transform update: (10, 20)
    Physics update: velocity 5

この例は各エンティティが状態を持つ独自のコンポーネントを保有するので排他的所有権を使います。同じコンポーネントクラスは再利用できますが、同一の可変 PhysicsComponent インスタンスを二人のプレイヤーで共有すると状態が意図せず連動します。共有所有権は明確に必要な場合だけ選択します。この小規模な例では管理システムは不要です。

## 長所と制約

柔軟性、拡張、再利用、責務分離を実現できます。一方、依存・寿命管理、複数オブジェクトのメモリ負担、仮想呼び出し、実行時検索などの費用があります。数千エンティティなら型ごとに平坦なデータを保存し一括更新する ECS で局所性を改善できますが、すべてのオブジェクト指向コンポーネント設計が ECS というわけではありません。

ゲーム、UI 部品、IoT センサー、データ処理にも応用できます。初期化・除去・更新順序を定義し、走査中に無効化する構造変更は安全な時点まで遅延します。単独コンポーネント、組合せ、依存欠落、動的除去をテストしましょう。
