---
layout: single
lang: en
locale: en-US
title: "Template Method: share a fixed workflow while varying individual steps"
excerpt: "Learn the template method and extension hooks with C#, compare Strategy and test exceptional paths."
description: "Learn the template method and extension hooks with C#, compare Strategy and test exceptional paths."
permalink: /en/design-pattern/template-method-fixed-workflow/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:16:01 +0900
last_modified_at: 2027-01-01 13:33:25 +0900
---

## Do you have to repeat a common workflow for each feature?

CSV and JSON reports may differ in output format but share input validation, content creation and saving steps. If every implementation rewrites the entire procedure, required steps may be missed. The Template Method pattern puts the common sequence in a base class and implements only the varying steps in subclasses.

## 1. C# example

```csharp
using System.Text.Json;

public abstract class ReportExporter
{
    // Non-virtual method: it cannot be overridden normally.
    public string Export(IReadOnlyList<int> values)
    {
        if (values.Count == 0)
            throw new ArgumentException("No data");

        var result = Render(values);
        if (string.IsNullOrWhiteSpace(result))
            throw new InvalidOperationException("Empty export");

        return result;
    }

    protected abstract string Render(IReadOnlyList<int> values);
}

public sealed class CsvExporter : ReportExporter
{
    protected override string Render(IReadOnlyList<int> values)
        => "value\n" + string.Join("\n", values);
}

public sealed class JsonExporter : ReportExporter
{
    protected override string Render(IReadOnlyList<int> values)
        => JsonSerializer.Serialize(values);
}
```

```csharp
ReportExporter csv = new CsvExporter();
ReportExporter json = new JsonExporter();
var data = new[] { 10, 20 };

if (csv.Export(data) != "value\n10\n20")
    throw new Exception("CSV mismatch");
if (json.Export(data) != "[10,20]")
    throw new Exception("JSON mismatch");
```

The base class manages Export's common validation and return sequence. Subclasses implement only Render. Real CSV containing arbitrary strings or multiple columns requires correct escaping and encoding; consider a tested CSV library.

## 2. Difference from Strategy

Template Method uses inheritance to share the structure of an algorithm and override only certain steps. Strategy passes a separate object or function to execute an algorithm. Template Method fits implementations with many common stages and no need to change strategies after creation. Strategy or function composition may be better when algorithms must be swapped and combined at runtime.

## 3. Avoid excessive inheritance

Subclasses are tightly coupled if they directly modify base-class fields or implicitly need to know the base method's call order. Pass required inputs as arguments and document the output contract for extension points. If optional hooks multiply or steps require different orderings, consider an explicit collaborating-object pipeline.

## 4. Practical tests

- Empty input is consistently rejected by all implementations.
- The shared validation rejects an empty output.
- Normal output formats match their contracts.
- A rendering exception cannot incorrectly trigger later saving or state updates.

Inheritance removes duplicated code. First confirm that the actual validation, error handling and saving workflow really should be the same for all implementations.

## References

- [Microsoft Learn: Abstract and sealed classes](https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/classes-and-structs/abstract-and-sealed-classes-and-class-members)
- [Microsoft Learn: Polymorphism](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/object-oriented/polymorphism)
