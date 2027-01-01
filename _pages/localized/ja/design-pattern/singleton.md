---
layout: single
lang: ja
locale: ja-JP
title: "C++ Singletonパターン：唯一のインスタンス、寿命、スレッド安全性"
excerpt: "ローカルstatic方式・ミューテックス方式とグローバル状態のコストを解説します。"
description: "ローカルstatic方式・ミューテックス方式とグローバル状態のコストを解説します。"
permalink: /ja/design-pattern/singleton/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-27
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Singletonとは

Singletonは定義されたプロセスまたはスコープでクラスのインスタンスを一つに制限し、アクセスポイントを提供します。設定管理やログ調整など、本当に一つの共有サービスが必要な場合に有効です。

## 利点とコスト

一つのオブジェクトにより重複した初期化・記憶を避け、共有状態を調整しアクセスを簡単にできます。一方でグローバルアクセスは依存を隠し、結合度を上げ、テストを順序依存にし、並行処理や寿命の問題を生みます。単一DB接続がコネクションプールより優れるとは限りません。

インターフェース、依存性注入、スコープ付き寿命を検討します。初期化の安全性とその後の並行利用は別問題です。C++11の関数ローカルstaticの初期化は安全ですが、可変メソッドの並行実行は保証しません。必要な共有状態を同期します。

## C++実装例

### 基本のローカルstatic

```cpp
#include <iostream>

class Singleton {
private:
    // privateコンストラクタで外部からの生成を防ぐ。
    Singleton() {
        std::cout << "Singletonのコンストラクタを呼び出し" << std::endl;
    }

    // コピー構築・代入を禁止する。
    Singleton(const Singleton&) = delete;
    Singleton& operator=(const Singleton&) = delete;

public:
    // 静的メソッドから唯一のインスタンスを返す。
    static Singleton& getInstance() {
        // ローカルstaticの初期化はスレッドセーフ（C++11以降）。
        static Singleton instance;
        return instance;
    }

    void doSomething() {
        std::cout << "Singleton::doSomething()を呼び出し" << std::endl;
    }
};

int main() {
    // getInstance()からSingletonにアクセス。
    Singleton& instance1 = Singleton::getInstance();
    instance1.doSomething();

    Singleton& instance2 = Singleton::getInstance();
    instance2.doSomething();

    // 両参照は同一オブジェクトを指す。
    if (&instance1 == &instance2) {
        std::cout << "instance1とinstance2は同じオブジェクトです。" << std::endl;
    }

    return 0;
}
```

### 静的メンバーとミューテックス

元の手動ポインタ例では解放後にダングリングポインタが残る恐れがありました。C++11のRAII版に改善します。アクセスごとにロックするため通常はローカルstaticを優先できます。

```cpp
#include <iostream>
#include <memory>
#include <mutex>

class Singleton {
    Singleton() = default;
    Singleton(const Singleton&) = delete;
    Singleton& operator=(const Singleton&) = delete;
    static std::unique_ptr<Singleton> instance;
    static std::mutex mutex;
public:
    static Singleton& getInstance() {
        std::lock_guard<std::mutex> lock(mutex);
        if (!instance) instance.reset(new Singleton());
        return *instance;
    }
    ~Singleton() = default;
};
std::unique_ptr<Singleton> Singleton::instance;
std::mutex Singleton::mutex;
int main() {
    auto& a = Singleton::getInstance();
    auto& b = Singleton::getInstance();
    std::cout << std::boolalpha << (&a == &b) << '\n';
}
```

### Meyers Singleton：ムーブも禁止

```cpp
#include <iostream>

class Singleton {
private:
    // privateコンストラクタで外部生成を禁止。
    Singleton() {
        std::cout << "Singletonのコンストラクタを呼び出し" << std::endl;
    }

    // コピーコンストラクタを削除
    Singleton(const Singleton&) = delete;

    // コピー代入を削除
    Singleton& operator=(const Singleton&) = delete;

    // ムーブコンストラクタを削除
    Singleton(Singleton&&) = delete;

    // ムーブ代入を削除
    Singleton& operator=(Singleton&&) = delete;

public:
    // 唯一のインスタンスへの静的アクセサ
    static Singleton& getInstance() {
        static Singleton instance; // 関数ローカルstaticが要点。
        return instance;
    }

    void doSomething() {
        std::cout << "Singleton::doSomething()を呼び出し" << std::endl;
    }

    // 必要に応じてデストラクタをprivateにできるが、
    // 通常は既定デストラクタで十分。
    ~Singleton() {
        std::cout << "Singletonのデストラクタを呼び出し" << std::endl;
    }
};

int main() {
    // getInstance()からアクセス
    Singleton& instance1 = Singleton::getInstance();
    instance1.doSomething();

    Singleton& instance2 = Singleton::getInstance();
    instance2.doSomething();

    // 両参照は同じオブジェクトを指す
    if (&instance1 == &instance2) {
        std::cout << "instance1とinstance2は同じオブジェクトです。" << std::endl;
    }

    return 0;
}
```

## 検証

各例を別プログラムとしてC++11以降でコンパイルします。すべてのアクセスが同じアドレスを返すこと、並行初期化と可変メソッドの安全性を別々にテストします。翻訳単位をまたぐ破棄順序には依存せず、グローバルな一意性が不要な場合は生成時にインスタンスを注入します。
