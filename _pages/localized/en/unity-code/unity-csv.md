---
layout: single
lang: en
locale: en-US
title: "Read and write CSV in Unity: rows, columns and JSON detail records"
excerpt: "Read simple CSV safely, update selected columns without dropping rows, and combine tabular data with JSON."
description: "Read simple CSV safely, update selected columns without dropping rows, and combine tabular data with JSON."
permalink: /en/unity-code/unity-csv/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-15
last_modified_at: 2027-01-01
---

## What CSV represents

CSV stores tabular text as comma-separated values, convenient for tools such as spreadsheets, database export, level tables and item lists. It is compact and easy to inspect but lacks native nested structures and types. Both CSV and JSON can be used cross-language; validation is an application concern for either.

![CSV and JSON comparison from the source](https://github.com/user-attachments/assets/669ddd46-ff9f-4313-bf32-c0ef31170c47)

| Requirement | Typical choice |
|---|---|
| Simple table or large streamed rows | CSV |
| Nested objects and arrays | JSON |
| External spreadsheet authoring | CSV |
| Explicit structured schemas and object contracts | JSON plus validation |

## Read rows, write rows and edit columns

For a *known simple format* in which values never contain embedded commas, quotation marks or newlines, String.Split is sufficient. Standard CSV supports quoted fields including embedded commas, doubled quotes and line breaks. For that format, use a tested CSV library instead, not this simple parser.

```csharp
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;

public static class SimpleCsv
{
    // Contract: no quoting, embedded commas, or embedded newlines.
    public static IEnumerable<string[]> ReadRows(string path)
    {
        using (var reader = new StreamReader(path, Encoding.UTF8))
        {
            string line;
            while ((line = reader.ReadLine()) != null)
            {
                if (line.Contains("\""))
                    throw new FormatException("Quoted CSV requires a real CSV parser");
                yield return line.Split(',');
            }
        }
    }

    public static void WriteRows(string path, IEnumerable<string[]> rows)
    {
        using (var writer = new StreamWriter(path, false, new UTF8Encoding(false)))
        {
            foreach (var row in rows)
            {
                if (row.Any(x => x == null || x.IndexOfAny(new[] { ',', '"', '\r', '\n' }) >= 0))
                    throw new FormatException("Unsupported CSV data");
                writer.WriteLine(string.Join(",", row));
            }
        }
    }

    public static void UpdateColumn(string inputPath, string outputPath,
                                    int column, string newValue)
    {
        if (column < 0) throw new ArgumentOutOfRangeException(nameof(column));
        // Distinct input/output paths are essential: overwriting input while
        // reading would truncate it before enumeration finishes.
        if (Path.GetFullPath(inputPath) == Path.GetFullPath(outputPath))
            throw new ArgumentException("Use a separate output path");
        var rows = ReadRows(inputPath).Select(row =>
        {
            if (row.Length > column) row[column] = newValue;
            return row;
        });
        WriteRows(outputPath, rows);
    }
}
```

Read rows lazily and inspect a zero-based column only when it exists:

```csharp
foreach (string[] row in SimpleCsv.ReadRows(inputPath))
{
    if (row.Length > 2) UnityEngine.Debug.Log(row[2]);
}
SimpleCsv.UpdateColumn(inputPath, outputPath, 2, "new value");
```

Use a separate output path for edits, preserve rows with missing columns, and skip or preserve a header intentionally. Test expected column count and numeric parsing. Store writable files under Application.persistentDataPath, not a read-only packaged asset location. For user-controlled cells opened in spreadsheets, also consider spreadsheet formula interpretation.

## Combine CSV and JSON

An item list can store item IDs and names in CSV, with detailed effects or descriptions in a separate JSON asset for each ID. Similarly, simple game configuration or level dimensions can be tabular, while player-specific setting structures and nested level object properties can be JSON.

For a demonstration, create a CSV TextAsset with an id,name header and plain unquoted rows. Put item detail JSON TextAssets in Assets/Resources/Items, for example Items/7.json. The Resources.Load path excludes the extension.

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable] public class ItemDetail
{
    public string description;
    public string[] effects;
}

public class DataManager : MonoBehaviour
{
    [SerializeField] TextAsset csvData;
    public void LoadData()
    {
        string[] lines = csvData.text.Split('\n');
        for (int i = 1; i < lines.Length; i++)  // Skip header.
        {
            string line = lines[i].TrimEnd('\r');
            if (string.IsNullOrWhiteSpace(line)) continue;
            if (line.Contains("\"")) continue; // Simple-input contract only.
            string[] cells = line.Split(',');
            if (cells.Length < 2 || !int.TryParse(cells[0], out int id))
            {
                Debug.LogWarning($"Invalid row {i + 1}");
                continue;
            }

            TextAsset detail = Resources.Load<TextAsset>($"Items/{id}");
            if (detail == null)
            {
                Debug.LogWarning($"Missing item details: {id}");
                continue;
            }
            ItemDetail parsed = JsonUtility.FromJson<ItemDetail>(detail.text);
            if (parsed != null)
                Debug.Log($"{cells[1]}: {parsed.description}");
        }
    }
}
```

In a production app, replace this constrained row parser with a library when fields include commas or quotes, validate each JSON detail and handle parse exceptions. Validate foreign-key consistency between the two files, especially missing or duplicate IDs. Keep data versions and paths coherent.

## Check the implementation

Try an empty file, a header, short or malformed rows, Unicode values, and a missing JSON record. Compare row counts before and after a column update. A real parser should also be tested on escaped quotations and multiline cells.
