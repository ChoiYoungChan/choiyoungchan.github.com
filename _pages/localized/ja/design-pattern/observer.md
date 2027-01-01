---
layout: single
lang: ja
locale: ja-JP
title: "C++ Observerパターン：状態変更を購読者へ通知する"
excerpt: "Observerインターフェース、購読寿命、イベント通知、利用時の制約を解説します。"
description: "Observerインターフェース、購読寿命、イベント通知、利用時の制約を解説します。"
permalink: /ja/design-pattern/observer/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-02-13
last_modified_at: 2027-01-01 23:00:00 +0900
---

## 概念

Observerは一対多の依存関係を定義します。SubjectがObserver一覧を保持し、状態変更を通知します。

## 構成要素と動作

Subjectは購読と通知を管理し、Observerは更新操作を定義します。ConcreteSubjectは実状態を持ち、ConcreteObserverは反応を実装します。Observerが登録し、Subjectが状態を変え、登録済みObserverへ通知し、それぞれが更新を処理します。

## 長所と短所

Subjectは具体的なObserver型を知る必要がなく結合度が下がり、新しいObserver追加時にも変更不要です。実行時に登録・解除できます。変更頻度が高いと不要な処理が増え、暗黙の通知経路はデバッグしにくくなります。

## 活用例

GUIのクリック・テキスト変更、Model変更のViewへの通知、データ更新のアラートなどで利用します。

## C++実装例

```cpp
#include <iostream>
#include <vector>
#include <string>

// Observer インターフェース
class Observer {
public:
    virtual ~Observer() {}
    virtual void update(const std::string& message) = 0;
};

// Subject インターフェース
class Subject {
public:
    virtual ~Subject() {}
    virtual void attach(Observer* observer) = 0;
    virtual void detach(Observer* observer) = 0;
    virtual void notify() = 0;
};

// ConcreteSubject
class ConcreteSubject : public Subject {
private:
    std::vector<Observer*> observers;
    std::string message;

public:
    void attach(Observer* observer) override {
        observers.push_back(observer);
    }

    void detach(Observer* observer) override {
        for (auto it = observers.begin(); it != observers.end(); ++it) {
            if (*it == observer) {
                observers.erase(it);
                return;
            }
        }
    }

    void notify() override {
        for (Observer* observer : observers) {
            observer->update(message);
        }
    }

    void setMessage(const std::string& msg) {
        message = msg;
        notify(); // 状態変更をObserverに通知
    }
};

// ConcreteObserver
class ConcreteObserver : public Observer {
private:
    std::string name;

public:
    ConcreteObserver(const std::string& n) : name(n) {}

    void update(const std::string& message) override {
        std::cout << name << " received message: " << message << std::endl;
    }
};

int main() {
    ConcreteSubject subject;
    ConcreteObserver observer1("Observer 1");
    ConcreteObserver observer2("Observer 2");

    subject.attach(&observer1);
    subject.attach(&observer2);

    subject.setMessage("Hello, observers!");
    subject.setMessage("Another message!");

    subject.detach(&observer1);

    subject.setMessage("Only observer 2 will receive this.");

    return 0;
}
```

Subjectは非所有ポインタを保持します。この例では通知中に両Observerの寿命が維持されます。本番では破棄前に購読解除します。安全な反復処理を設計せずコールバック中に購読一覧を変更せず、契約に含まれないnull・重複登録を拒否します。

## 練習

最初の二つのメッセージは両Observer、observer1の解除後はobserver2のみに届きます。購読なし、重複、コールバック例外、解除をテストします。並行通知では同期方法・順序を明示するか実績あるイベント機構を利用します。
