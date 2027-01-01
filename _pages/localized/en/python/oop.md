---
layout: single
lang: en
locale: en-US
title: "Python object-oriented programming: classes, inheritance, polymorphism and encapsulation"
excerpt: "Model objects and behavior, understand member variables and methods, and protect object invariants."
description: "Model objects and behavior, understand member variables and methods, and protect object invariants."
permalink: /en/python/oop/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## Organize state and behavior with objects

OOP groups data and behavior into objects; attributes represent state and methods define operations. It can improve reuse and maintainability when responsibilities are clear.

## 1. Classes and instances

A class defines the structure and operations of objects.

```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def bark(self):
        print("Woof!")
```

Create an instance and access attributes or methods with a dot.

```python
my_dog = Dog("Buddy", 3)
```

```python
print(my_dog.name)  # Output: Buddy
my_dog.bark()      # Output: Woof!
```

## 2. Inheritance

A subclass inherits the base behavior and may specialize it.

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
my_dog.speak()  # Output: Woof!
```

Here the second Dog definition replaces the earlier class name; the example is a separate implementation.

## 3. Polymorphism

A shared operation can behave differently according to the runtime object.

```python
def animal_sound(animal):
    animal.speak()

my_dog = Dog("Buddy")
my_cat = Animal("Whiskers") #Create an Animal instance

animal_sound(my_dog)  # Output: Woof!
animal_sound(my_cat)  # Output: ...
```

Duck typing allows objects with a suitable speak() method even when no common base class is declared.

## 4. Encapsulation

Encapsulation establishes a contract for state transitions rather than exposing unrestricted mutations. Python's double underscore uses name mangling, not an absolute privacy or security boundary.

```python
class BankAccount:
    def __init__(self, balance):
        if balance < 0:
            raise ValueError("Negative balance")
        self.__balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Positive deposit required")
        self.__balance += amount

    def withdraw(self, amount):
        if not 0 < amount <= self.__balance:
            raise ValueError("Invalid amount or insufficient balance")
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

This improves the original exercise by preventing a negative withdrawal from increasing the balance. Real financial software also needs transactions, authorization and exact money representation.

## 5. Class and instance variables

Class variables are shared by instances unless shadowed; instance variables belong to individual instances.

```python
class Circle:
    pi = 3.14  # Class variable

    def __init__(self, radius):
        self.radius = radius  # Instance variable

    def area(self):
        return Circle.pi * (self.radius ** 2)

circle1 = Circle(5)
circle2 = Circle(10)

print(circle1.area())  # Output: 78.5
print(circle2.area())  # Output: 314.0
```

Avoid shared mutable class state unless intentional.

## 6. Static and class methods

A staticmethod receives no implicit self or cls; a classmethod receives cls, useful for alternative constructors.

```python
class MathUtils:
    @staticmethod
    def add(a, b):
        return a + b

    @classmethod
    def multiply(cls, a, b):
        return a * b

print(MathUtils.add(3, 5))      # Output: 8
print(MathUtils.multiply(2, 4)) # Output: 8
```

## 7. Practice

Create two accounts, change one and verify the other is unchanged. Test negative deposits and withdrawals. Use inheritance only for true substitutability; composition often better represents independent capabilities.

## Reference

- [Python classes](https://docs.python.org/3/tutorial/classes.html)
