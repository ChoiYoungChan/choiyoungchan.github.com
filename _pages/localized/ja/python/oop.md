---
layout: single
lang: ja
locale: ja-JP
title: "Pythonオブジェクト指向：クラス、継承、ポリモーフィズム、カプセル化"
excerpt: "オブジェクトの状態と動作、変数・メソッド、オブジェクトの不変条件を学びます。"
description: "オブジェクトの状態と動作、変数・メソッド、オブジェクトの不変条件を学びます。"
permalink: /ja/python/oop/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## オブジェクトで状態と振る舞いを整理する

OOPはデータと動作をオブジェクトにまとめます。属性は状態を、メソッドは動作を表し、責務を明確にすると再利用性と保守性が向上します。

## 1. クラスとインスタンス

クラスはオブジェクトの構造と動作を定義します。

```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def bark(self):
        print("Woof!")
```

インスタンスを生成し、ドットで属性やメソッドにアクセスします。

```python
my_dog = Dog("Buddy", 3)
```

```python
print(my_dog.name)  # 出力: Buddy
my_dog.bark()      # 出力: Woof!
```

## 2. 継承

派生クラスは基底クラスの動作を引き継ぎ、必要に応じて専門化します。

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        print("...")

class Dog(Animal):
    def speak(self):
        print("Woof!")

my_dog = Dog("Buddy")
my_dog.speak()  # 出力: Woof!
```

ここでは二つ目のDog定義が以前のクラス名を置き換えます。別の例として扱います。

## 3. ポリモーフィズム

共通の操作が実行時のオブジェクトによって異なる動作を行います。

```python
def animal_sound(animal):
    animal.speak()

my_dog = Dog("Buddy")
my_cat = Animal("Whiskers") #Animalのインスタンスを作成

animal_sound(my_dog)  # 出力: Woof!
animal_sound(my_cat)  # 出力: ...
```

ダックタイピングでは同じ基底クラスがなくても適切なspeak()を持つオブジェクトを利用できます。

## 4. カプセル化

カプセル化は無制限な状態変更を許すのでなく、状態遷移の契約を設けます。Pythonの二重アンダースコアは名前マングリングであり、絶対的なプライバシー・セキュリティ境界ではありません。

```python
class BankAccount:
    def __init__(self, balance):
        if balance < 0:
            raise ValueError("残高は負にできません")
        self.__balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("入金額は正である必要があります")
        self.__balance += amount

    def withdraw(self, amount):
        if not 0 < amount <= self.__balance:
            raise ValueError("不正な金額または残高不足")
        self.__balance -= amount

    def get_balance(self):
        return self.__balance

account = BankAccount(1000)
account.deposit(500)
try:
    account.withdraw(2000)
except ValueError as exc:
    print(exc)
assert account.get_balance() == 1500
```

元の例を改善し、負の出金額で残高が増加しないようにしました。実際の金融ソフトにはトランザクション、認可、正確な金額表現も必要です。

## 5. クラス変数とインスタンス変数

クラス変数は上書きされない限り共有され、インスタンス変数は各インスタンスに属します。

```python
class Circle:
    pi = 3.14  # クラス変数

    def __init__(self, radius):
        self.radius = radius  # インスタンス変数

    def area(self):
        return Circle.pi * (self.radius ** 2)

circle1 = Circle(5)
circle2 = Circle(10)

print(circle1.area())  # 出力: 78.5
print(circle2.area())  # 出力: 314.0
```

意図していない可変クラス変数の共有には注意します。

## 6. 静的メソッドとクラスメソッド

staticmethodはselfやclsを暗黙に受け取らず、classmethodはclsを受け取ります。後者は代替コンストラクタなどに適します。

```python
class MathUtils:
    @staticmethod
    def add(a, b):
        return a + b

    @classmethod
    def multiply(cls, a, b):
        return a * b

print(MathUtils.add(3, 5))      # 出力: 8
print(MathUtils.multiply(2, 4)) # 出力: 8
```

## 7. 練習

二つの口座を作り、一方の変更が他方に影響しないことを確認します。負の入出金をテストします。代替可能な関係に継承を使い、独立した機能はコンポジションを検討します。

## 参考資料

- [Pythonクラス](https://docs.python.org/3/tutorial/classes.html)
