---
layout: single
lang: ja
locale: ja-JP
title: "MVPパターン：C#のインターフェースで表示ロジックをテストする"
excerpt: "Passive View、Presenterの調整、MVCとの差、簡易ログインを解説します。"
description: "Passive View、Presenterの調整、MVCとの差、簡易ログインを解説します。"
permalink: /ja/design-pattern/mvp/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-16
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Model-View-Presenter

MVPはMVCに関連するプレゼンテーション設計です。PresenterがModelとViewを仲介し、テストで置換できるViewインターフェースを用いることが多いです。

![MVPフロー：ViewからPresenterへ入力し、Modelと調整したPresenterがViewを更新](https://github.com/user-attachments/assets/a3d51509-fc20-4e67-b88b-3fcd69e7a031)

## 責務と動作

Modelはデータと業務規則を表します。Viewは結果表示と入力を担当し、イベントを転送します。PresenterはModelを呼び結果を受け取り、Viewへ更新を指示します。Passive ViewのMVPではModelとViewは直接通信しません。

利用者の入力をViewがPresenterへ渡し、PresenterがModelに処理を依頼し、結果でViewを更新します。

## 長所と短所

Fake ViewでPresenterをテストし、UI変更の影響を分離できます。責務分離によって再利用・保守性が高まります。一方、追加のインターフェースやイベント連携は小規模アプリでは過剰になる場合があります。Presenterは具体的なウィジェットでなくViewの契約に依存します。

## MVCとMVPの比較

MVCの実装形態ではViewがModelを直接観察することがあります。MVPは通常Presenterが表示の流れを担当し、受動的なViewインターフェースを利用します。依存を制御できないならどちらも自動的にテスト容易になるわけではありません。

## C#実装例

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

固定の認証情報は表示フローを説明する学習用です。実アプリで平文パスワードをハードコードしてはいけません。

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

### エントリーポイント

```csharp
var view = new LoginView();
var presenter = new LoginPresenter(view, new UserModel());
view.GetUserInput();
presenter.HandleLogin();
```

各クラスを分けコンソールプロジェクトでコンパイルします。本番ではソルト付きパスワードハッシュを検証し、認証情報のログ記録や端末へのエコーを避けます。

## 検証

正しい・誤ったテスト値を渡し、表示メッセージを確認します。Fake ILoginViewでテスト認証情報を返しDisplayMessageを記録すればConsoleなしにPresenterを検証できます。認証ポリシーはPresenterでなくModelまたはサービスに置きます。
