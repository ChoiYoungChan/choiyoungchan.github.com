---
layout: single
lang: en
locale: en-US
title: "MVP Pattern: test presentation logic through an interface in C#"
excerpt: "Understand passive views, Presenter coordination, MVC differences and a demonstration login."
description: "Understand passive views, Presenter coordination, MVC differences and a demonstration login."
permalink: /en/design-pattern/mvp/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-16
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Model-View-Presenter

MVP is a presentation architecture related to MVC. A Presenter mediates between Model and View, often through a View interface that can be replaced during tests.

![MVP flow: View sends input to Presenter, Presenter coordinates Model and updates View](https://github.com/user-attachments/assets/a3d51509-fc20-4e67-b88b-3fcd69e7a031)

## Responsibilities and flow

Model represents data and business rules. View displays results, gathers user input and forwards events. Presenter coordinates the Model, obtains results and commands the View to update. In passive-view MVP, Model and View do not communicate directly.

The user supplies input, View forwards it to Presenter, Presenter calls the Model and receives a result, then instructs View to display it.

## Benefits and costs

A Presenter can be tested using a fake View, and UI changes can be isolated. Clear division improves reuse and maintainability. Extra interface and event wiring can be excessive for a small application. Presenter still depends on the View contract, not its concrete widgets.

## MVC compared with MVP

MVC variants may support View observing Model directly; MVP commonly makes Presenter responsible for presentation flow and uses a passive interface. Neither pattern is inherently more testable unless dependencies can be controlled.

## C# example

### Model

```csharp
using System;

public class UserModel
{
    private readonly string validUsername = "user";
    private readonly string validPassword = "password";

    public bool ValidateUser(string username, string password)
    {
        return username == validUsername && password == validPassword;
    }
}
```

This toy model uses fixed credentials to demonstrate presentation flow only. Do not use plain-text hardcoded passwords in an actual application.

### View

```csharp
using System;

public interface ILoginView
{
    string Username { get; }
    string Password { get; }
    void DisplayMessage(string message);
}

public class LoginView : ILoginView
{
    public string Username { get; private set; }
    public string Password { get; private set; }

    public void GetUserInput()
    {
        Console.Write("Enter Username: ");
        Username = Console.ReadLine();

        Console.Write("Enter Password: ");
        Password = Console.ReadLine();
    }

    public void DisplayMessage(string message)
    {
        Console.WriteLine(message);
    }
}
```

### Presenter

```csharp
public class LoginPresenter
{
    private readonly ILoginView _view;
    private readonly UserModel _model;

    public LoginPresenter(ILoginView view, UserModel model)
    {
        _view = view;
        _model = model;
    }

    public void HandleLogin()
    {
        string username = _view.Username;
        string password = _view.Password;

        if (_model.ValidateUser(username, password))
        {
            _view.DisplayMessage("Login Successful!");
        }
        else
        {
            _view.DisplayMessage("Invalid Username or Password.");
        }
    }
}

```

### Entry point

```csharp
var view = new LoginView();
var presenter = new LoginPresenter(view, new UserModel());
view.GetUserInput();
presenter.HandleLogin();
```

Compile in a console project with each class separated. A real service validates salted password hashes and avoids credentials in logs or terminal echo.

## Verification

Supply correct and incorrect test values and verify the associated message. Implement a fake ILoginView that returns test credentials and records DisplayMessage; this enables Presenter tests without Console. Keep authentication policy in the model/service, not the Presenter.
