---
layout: single
lang: ja
locale: ja-JP
title: "MVCパターン：Model・View・Controllerの分離をC#で学ぶ"
excerpt: "MVCの責務、入力フロー、保守性とC#コンソール電卓を解説します。"
description: "MVCの責務、入力フロー、保守性とC#コンソール電卓を解説します。"
permalink: /ja/design-pattern/mvc/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-16
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Model-View-Controller

MVCはデータ・業務ロジック、表示、入力の調整を分離し、責務を明確にして保守性と拡張性を向上させます。

![利用者の操作・Controller・Model・Viewの通信フロー](https://github.com/user-attachments/assets/e9bf2a7b-9b94-4a40-a85c-29b5f3632ae4)

## 構成要素

- Modelは業務状態と規則を管理し、永続化を利用することもあります。具体的なViewやControllerを知る必要はありません。
- Viewはデータを表示し、フレームワークに従って操作を転送します。
- Controllerは入力を解釈して業務操作を呼び、表示結果を調整します。

## 動作フロー

利用者がViewを操作し、Controllerが入力を解釈してModelを更新し、新しい状態をViewが表示します。MVCの実装形態により、直接の観察、フレームワークのレンダリング、明示的な結果など更新方法が異なります。

## 長所と短所

各部を比較的独立に改修し、Modelを異なるViewで再利用し、ドメイン処理をテストできます。小規模アプリには部品が多すぎることもあり、境界が曖昧だとControllerの肥大化やViewへのロジック混入を招きます。

## C#コンソール電卓

### Model

```csharp
using System;

public class CalculatorModel
{
    public double Result { get; private set; }

    public void Add(double a, double b)
    {
        Result = a + b;
    }

    public void Subtract(double a, double b)
    {
        Result = a - b;
    }

    public void Multiply(double a, double b)
    {
        Result = a * b;
    }

    public void Divide(double a, double b)
    {
        if (b == 0)
        {
            throw new DivideByZeroException("Cannot divide by zero!");
        }
        Result = a / b;
    }
}

```

### View

```csharp
using System;

public class CalculatorView
{
    public void DisplayResult(double result)
    {
        Console.WriteLine($"Result: {result}");
    }

    public void DisplayError(string message)
    {
        Console.WriteLine($"Error: {message}");
    }

    public (double, double, string) GetUserInput()
    {
        Console.Write("Enter first number: ");
        double num1 = Convert.ToDouble(Console.ReadLine());

        Console.Write("Enter second number: ");
        double num2 = Convert.ToDouble(Console.ReadLine());

        Console.Write("Enter operation (+, -, *, /): ");
        string operation = Console.ReadLine();

        return (num1, num2, operation);
    }
}

```

### Controller

```csharp
using System;

public class CalculatorController
{
    private readonly CalculatorModel _model;
    private readonly CalculatorView _view;

    public CalculatorController(CalculatorModel model, CalculatorView view)
    {
        _model = model;
        _view = view;
    }

    public void PerformCalculation()
    {
        try
        {
            // 入力を取得
            var (num1, num2, operation) = _view.GetUserInput();

            // 演算処理
            switch (operation)
            {
                case "+":
                    _model.Add(num1, num2);
                    break;
                case "-":
                    _model.Subtract(num1, num2);
                    break;
                case "*":
                    _model.Multiply(num1, num2);
                    break;
                case "/":
                    _model.Divide(num1, num2);
                    break;
                default:
                    throw new InvalidOperationException("Invalid operation!");
            }

            // 結果を表示
            _view.DisplayResult(_model.Result);
        }
        catch (Exception ex)
        {
            // エラー処理
            _view.DisplayError(ex.Message);
        }
    }
}
```

### エントリーポイント

```csharp
var controller = new CalculatorController(new CalculatorModel(), new CalculatorView());
controller.PerformCalculation();
```

コンソールプロジェクトのProgram.csにエントリーポイントを、各クラスは別.csファイルに置きます。この例はCLI境界で例外を表示しますが、大きなアプリでは入力エラーと予想外の障害を区別します。

## 検証

正常な演算、ゼロ除算、不正入力を試します。コンソールなしにCalculatorModelを単体テストします。Controllerを独立にテストするならViewインターフェースを注入します。ここではdoubleを使いますが、金銭計算は別の数値契約が必要です。
