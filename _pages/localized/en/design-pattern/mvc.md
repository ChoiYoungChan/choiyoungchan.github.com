---
layout: single
lang: en
locale: en-US
title: "MVC Pattern: separate models, views and controllers with a C# example"
excerpt: "Explore MVC responsibilities, user-input flow, maintainability and a console calculator."
description: "Explore MVC responsibilities, user-input flow, maintainability and a console calculator."
permalink: /en/design-pattern/mvc/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-16
last_modified_at: 2027-01-01 23:00:00 +0900
---

## Model-View-Controller

MVC separates application data/domain logic, presentation and input coordination. It helps maintainability and extension by clarifying responsibilities.

![MVC flow between user interaction, controller, model and view](https://github.com/user-attachments/assets/e9bf2a7b-9b94-4a40-a85c-29b5f3632ae4)

## Participants

- Model maintains application state and rules and may use persistence. It need not know concrete View or Controller.
- View presents data and forwards user events according to the framework.
- Controller interprets input, invokes domain operations and coordinates a presentation response.

## Flow

User interacts with the View, Controller interprets the input and updates the Model, and the new state is presented by the View. MVC variants differ in how views receive updates: direct observation, framework rendering or an explicit result.

## Benefits and costs

Parts can be changed more independently, domain logic can be tested, and models reused with different views. Small applications may not need so many components; unclear boundaries can lead to fat controllers or logic in views.

## C# console example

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
            // Get user input
            var (num1, num2, operation) = _view.GetUserInput();

            // Perform arithmetic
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

            // Display result
            _view.DisplayResult(_model.Result);
        }
        catch (Exception ex)
        {
            // Handle the error
            _view.DisplayError(ex.Message);
        }
    }
}
```

### Program entry point

```csharp
var controller = new CalculatorController(new CalculatorModel(), new CalculatorView());
controller.PerformCalculation();
```

Place entry point in Program.cs and the classes in separate .cs files of a console project. The example catches exceptions at the CLI boundary to show errors; larger applications should distinguish expected input errors and unexpected faults.

## Verification

Test a valid operation, zero divisor and invalid input. Unit-test CalculatorModel without any console interaction. Inject a view interface if you need isolated Controller tests. The calculator uses double for demonstration; money calculations need an appropriate numeric contract.
