---
layout: single
lang: ja
locale: ja-JP
title: "C++ の Adapter パターン：互換性のないインターフェースを接続する"
excerpt: "既存サービスを改変せず期待されるインターフェースの背後に統合する方法です。"
description: "既存サービスを改変せず期待されるインターフェースの背後に統合する方法です。"
permalink: /ja/design-pattern/adapter-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-02-25
last_modified_at: 2027-01-01
---

## Adapter パターンとは

既存システムと新しいシステムのインターフェースが互換でない場合、直接接続できません。Adapter はクライアントが期待するインターフェースを実装し、既存実装へ変換して委譲する層を追加する構造パターンです。

レガシー・第三者コードを変更せず統合し、再利用性、互換性、依存境界の明確化に役立ちます。

## 構成要素

- Client：期待する Target インターフェースに依存するコード。
- Target：クライアントが呼ぶインターフェース。
- Adaptee：互換でない契約を持つ既存 API やクラス。
- Adapter：Target を実装して Adaptee へ変換・委譲します。

この例では合成によるオブジェクトアダプタを使います。対応する言語で継承型のクラスアダプタも利用できますが、Adaptee と強く結合しやすい点に注意します。

## C++ の例

```cpp
#include <iostream>

class Target {
public:
    virtual ~Target() = default;
    virtual void Request() const {
        std::cout << "Target: default request\n";
    }
};

class Adaptee {
public:
    void SpecificRequest() const {
        std::cout << "Adaptee: old-system request\n";
    }
};

class Adapter final : public Target {
    const Adaptee& adaptee_;
public:
    explicit Adapter(const Adaptee& a) : adaptee_(a) {}

    void Request() const override {
        std::cout << "Adapter converting... ";
        adaptee_.SpecificRequest();
    }
};

void Client(const Target& service) {
    service.Request();
}

int main() {
    Adaptee oldSystem;
    Adapter adapter(oldSystem);
    Client(adapter);
}
```

Client は Target に依存します。Adapter が Request を SpecificRequest に変換し、元の Adaptee を変更する必要はありません。期待出力：

    Adapter converting... Adaptee: old-system request

元の例は手動確保と生ポインタを使っていましたが、ここではスタック寿命と null にならない借用 const 参照を明示します。oldSystem は adapter より長寿命です。Adapter がサービスを所有する契約なら所有メンバ、unique_ptr、または意図的な shared_ptr を使います。短寿命の Adaptee への参照を持つ Adapter を返してはいけません。

## トレードオフと用途

ベンダー API への依存を減らし、互換変更を一箇所に集約できます。一方、変換処理が増え費用が発生する可能性があります。より重要なのは意味の変換です。メソッドの引数を合わせられてもエラーコード、単位、タイムアウト、所有権、キャンセル、副作用の契約が異なることがあります。

古いデータ API と新しいリポジトリ、PayPal や Stripe のような外部決済 API と内部決済層、Windows/Linux 間のネットワーク API の差などに利用できます。境界に変換ロジックを集め、テスト用・管理されたバックエンドで正常ケースと失敗ケースを検証してください。決済や通信では、インターフェース変換によって厳密に一回の実行などの保証が自動的に一致するわけではありません。
