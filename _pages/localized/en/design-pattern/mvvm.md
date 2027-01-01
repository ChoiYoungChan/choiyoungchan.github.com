---
layout: single
lang: en
locale: en-US
title: "MVVM Pattern in C++: Qt properties and observer-based view models"
excerpt: "Understand Model, View and ViewModel, bindings and commands; see corrected Qt and standard-C++ examples."
description: "Understand Model, View and ViewModel, bindings and commands; see corrected Qt and standard-C++ examples."
permalink: /en/design-pattern/mvvm/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-01-15
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Model-View-ViewModel

MVVM separates UI, presentation logic and domain logic, particularly where data binding is supported. Model holds domain data and rules; View renders and receives user input; ViewModel presents UI-ready state and commands, updates the Model and manages loading or error state.

## Participants

- Model: entities such as Person, Product and Order, data access and business rules.
- View: widgets, layout, user interactions and bindings to ViewModel properties.
- ViewModel: view-specific data, commands for user actions and presentation state.

## Flow

Bind View properties to ViewModel values. A user's action invokes a command; the ViewModel updates the Model. When data changes, it notifies bindings, and the View refreshes.

## Benefits and costs

Separation improves testing without widgets, reuse and parallel work by UI and domain developers. Small views may not justify the abstraction, and an oversized ViewModel can mix unrelated responsibilities.

## Implementation in C++

Qt Quick/QML has declarative binding and signals/slots. WTL is a Windows API-based library with different capabilities; custom observer mechanisms are possible but increase complexity.

### Qt conceptual example

```cpp
#include <QObject>
#include <QString>
#include <QDebug>
#include <QCoreApplication>

// Model
class Person : public QObject {
    Q_OBJECT // Required for Qt signals and slots
    Q_PROPERTY(QString name READ name WRITE setName NOTIFY nameChanged) // Qt property system
public:
    QString name() const { return m_name; }
    void setName(const QString& name) {
        if (m_name != name) {
            m_name = name;
            emit nameChanged(); // Emit property change signal
        }
    }
signals:
    void nameChanged(); // Property change signal
private:
    QString m_name;
};

// ViewModel
class PersonViewModel : public QObject {
    Q_OBJECT
    Q_PROPERTY(QString displayName READ displayName NOTIFY displayNameChanged)
public:
    PersonViewModel(Person* person) : m_person(person) {
        connect(m_person, &Person::nameChanged, this, &PersonViewModel::updateDisplayName); // Connect model signal
        updateDisplayName();
    }
    QString displayName() const { return m_displayName; }
private slots: // Slot: invoked by the signal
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
    QCoreApplication a(argc, argv); // Console application

    Person person;
    person.setName("World");

    PersonViewModel viewModel(&person);

    QObject::connect(&viewModel, &PersonViewModel::displayNameChanged, [&viewModel](){
        qDebug() << viewModel.displayName(); // Print in place of a UI
    });

    person.setName("Qt");

    return 0;
}
```

The original signal had no parameters, so the callback now reads displayName() from the captured view model. This synchronous console demo returns after changing the name; a real interactive Qt app runs its event loop. Build with Qt Core and moc processing of Q_OBJECT classes (e.g. CMake AUTOMOC and the appropriate moc include for a class declared in a .cpp file).

### Standard C++ observer-based approach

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

// Observer interface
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

// View (Use console output)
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

    viewModel.attach(&view); // Attach view to ViewModel

    view.display(); // Initial display

    viewModel.setPersonName("New Name"); // Change Model via ViewModel
    // Observer notification refreshes the view automatically.

    viewModel.incrementAge();

    return 0;
}
```

The view receives automatic update calls from notifyObservers; no manual refresh after setPersonName is needed. The sample's pointers are non-owning; detach the observer before destruction. Tests should cover initial display, property changes and unsubscribe behavior.

## Practice

Verify that changing the name to Qt emits the expected display name; in the second example New Name and the incremented age should appear. Keep long-running work off the GUI thread and distinguish domain validation from presentation formatting.
