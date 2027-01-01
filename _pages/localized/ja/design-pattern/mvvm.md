---
layout: single
lang: ja
locale: ja-JP
title: "C++ MVVMパターン：QtプロパティとObserverを使ったViewModel"
excerpt: "Model・View・ViewModel、データバインディングとコマンド、Qtと標準C++の改善例を解説します。"
description: "Model・View・ViewModel、データバインディングとコマンド、Qtと標準C++の改善例を解説します。"
permalink: /ja/design-pattern/mvvm/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-01-15
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Model-View-ViewModel

MVVMはUI、表示ロジック、業務ロジックを分離し、特にデータバインディング対応環境で有効です。Modelは業務データと規則、Viewは表示・操作、ViewModelはUI向け状態・コマンドを公開しModelを更新し、ローディングやエラーを管理します。

## 構成要素

- Model：Person、Product、Orderなどのエンティティ、データアクセス、業務規則。
- View：ウィジェット、配置、利用者操作、ViewModelのプロパティへのバインディング。
- ViewModel：表示専用データ、操作コマンド、表示状態。

## フロー

ViewのプロパティをViewModelへバインドします。利用者操作でコマンドを呼び、ViewModelがModelを更新します。データが変更されるとバインディングへ通知し、Viewを更新します。

## 利点とコスト

ウィジェットなしのテスト、再利用、UIと業務開発者の並行作業が可能です。小さなViewでは抽象化が過剰になることもあり、ViewModelの肥大化で無関係な責務を混ぜないようにします。

## C++での実装

Qt Quick/QMLは宣言的なバインディングとシグナル・スロットを備えます。WTLはWindows APIベースで異なる機能を持ちます。独自Observerで構築する方法もありますが複雑さが増えます。

### Qtによる概念例

```cpp
#include <QObject>
#include <QString>
#include <QDebug>
#include <QCoreApplication>

// Model
class Person : public QObject {
    Q_OBJECT // Qtのシグナル・スロットに必要
    Q_PROPERTY(QString name READ name WRITE setName NOTIFY nameChanged) // Qtプロパティシステム
public:
    QString name() const { return m_name; }
    void setName(const QString& name) {
        if (m_name != name) {
            m_name = name;
            emit nameChanged(); // プロパティ変更シグナルを発行
        }
    }
signals:
    void nameChanged(); // プロパティ変更シグナル
private:
    QString m_name;
};

// ViewModel
class PersonViewModel : public QObject {
    Q_OBJECT
    Q_PROPERTY(QString displayName READ displayName NOTIFY displayNameChanged)
public:
    PersonViewModel(Person* person) : m_person(person) {
        connect(m_person, &Person::nameChanged, this, &PersonViewModel::updateDisplayName); // モデルのシグナルへ接続
        updateDisplayName();
    }
    QString displayName() const { return m_displayName; }
private slots: // スロット：シグナルで呼び出す関数
    void updateDisplayName() {
        m_displayName = "Hello, " + m_person->name();
        emit displayNameChanged();
    }
signals:
    void displayNameChanged();
private:
    Person* m_person;
    QString m_displayName;
};

int main(int argc, char *argv[]) {
    QCoreApplication a(argc, argv); // コンソールアプリの例

    Person person;
    person.setName("World");

    PersonViewModel viewModel(&person);

    QObject::connect(&viewModel, &PersonViewModel::displayNameChanged, [&viewModel](){
        qDebug() << viewModel.displayName(); // ビューの代わりにコンソール出力
    });

    person.setName("Qt");

    return 0;
}
```

元の変更シグナルには引数がないため、コールバックはキャプチャしたViewModelからdisplayName()を取得します。同期コンソールデモは名前を変更後に終了します。対話型Qtアプリではイベントループを実行します。Qt CoreとQ_OBJECTクラスのmoc処理が必要です（例：CMakeのAUTOMOC、.cppにクラスを定義した場合の適切なmocインクルード）。

### 標準C++のObserverを用いた実装

```cpp
#include <iostream>
#include <string>
#include <vector>
#include <functional> // std::function

// Model
class Person {
public:
    std::string name;
    int age;
};

// Observer インターフェース
class Observer {
public:
    virtual void update() = 0;
    virtual ~Observer() = default;
};

// ViewModel
class PersonViewModel {
public:
    PersonViewModel(Person& person) : person_(person) {}

    std::string getDisplayName() const {
        return "Name: " + person_.name + ", Age: " + std::to_string(person_.age);
    }

    void setPersonName(const std::string& newName) {
        person_.name = newName;
        notifyObservers();
    }

    void incrementAge() {
        person_.age++;
        notifyObservers();
    }

    void attach(Observer* observer) {
        observers_.push_back(observer);
    }

    void detach(Observer* observer) {
        for (auto it = observers_.begin(); it != observers_.end(); ++it) {
            if (*it == observer) {
                observers_.erase(it);
                return;
            }
        }
    }

private:
    void notifyObservers() {
        for (Observer* observer : observers_) {
            observer->update();
        }
    }

    Person& person_;
    std::vector<Observer*> observers_;
};

// View (コンソール出力で代用)
class ConsoleView : public Observer {
public:
    ConsoleView(PersonViewModel& viewModel) : viewModel_(viewModel) {}

    void display() {
        std::cout << viewModel_.getDisplayName() << std::endl;
    }

    void update() override {
        display();
    }

private:
    PersonViewModel& viewModel_;
};

int main() {
    Person person{"Initial Name", 20};
    PersonViewModel viewModel(person);
    ConsoleView view(viewModel);

    viewModel.attach(&view); // ViewをViewModelに登録

    view.display(); // 初期表示

    viewModel.setPersonName("New Name"); // ViewModelからModelを変更
    // Observer通知でViewが自動更新される。

    viewModel.incrementAge();

    return 0;
}
```

notifyObserversがViewのupdateを呼ぶのでsetPersonName後の手動更新は不要です。ポインタは非所有で、Observerは破棄前に解除します。初期表示、プロパティ変更、購読解除をテストします。

## 練習

名前をQtへ変更すると期待する表示名が通知されることを確認します。二番目の例はNew Nameと増加後の年齢が表示されます。長時間処理をGUIスレッドで実行せず、業務検証と表示整形を分離します。
