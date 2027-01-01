---
layout: single
lang: ja
locale: ja-JP
title: "UnityでCSVの保存・読み込み：行・列とJSON詳細データの併用"
excerpt: "簡易CSVの読み書き、行を失わない列の更新、表データとJSONの組み合わせを説明します。"
description: "簡易CSVの読み書き、行を失わない列の更新、表データとJSONの組み合わせを説明します。"
permalink: /ja/unity-code/unity-csv/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-15
last_modified_at: 2027-01-01
---

## CSVとは

CSVは値をカンマで区切った表形式のテキストで、表計算ソフト、DBエクスポート、レベル表、アイテム一覧で便利です。簡潔で確認しやすい一方、入れ子構造や型を直接表せません。CSV・JSONはどちらも多言語環境で使用でき、データ検証はアプリ側の責務です。

![元記事のCSVとJSONの比較](https://github.com/user-attachments/assets/669ddd46-ff9f-4313-bf32-c0ef31170c47)

| 要件 | 一般的な選択 |
|---|---|
| 単純な表・大容量の行単位処理 | CSV |
| 入れ子のオブジェクト・配列 | JSON |
| 外部表計算で編集 | CSV |
| 明確なオブジェクト構造とスキーマ | JSONと検証処理 |

## 行の読み書きと列の更新

埋め込みカンマ、引用符、改行が存在しないと保証された*簡易形式*ならString.Splitを使用できます。標準CSVは引用で囲んだカンマ、二重引用符、埋め込み改行を扱うため、その場合は十分に検証されたCSVライブラリを利用し、この簡易Parserは使いません。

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

行を遅延読み込みし、0始まりの対象列がある場合だけ取得します。

```csharp
foreach (string[] row in SimpleCsv.ReadRows(inputPath))
{
    if (row.Length > 2) UnityEngine.Debug.Log(row[2]);
}
SimpleCsv.UpdateColumn(inputPath, outputPath, 2, "new value");
```

更新時は別の出力パスを使い、対象列がない行も保持します。ヘッダーの扱いは意図的に区別します。期待する列数と数値変換を検証し、書込可能ファイルは通常Application.persistentDataPath内に保存します。ユーザー入力を表計算ソフトで開く際は数式解釈にも注意します。

## CSVとJSONの併用

アイテムID・名前をCSVで管理し、詳細な説明や効果をIDごとのJSONアセットで保持できます。ゲーム設定やレベル寸法を表に、ユーザー別設定や入れ子のオブジェクト属性をJSONに分ける方法もあります。

例としてid,nameのヘッダーと引用なしの行を持つCSV TextAssetを作ります。Assets/Resources/ItemsにItems/7.jsonなど詳細JSON TextAssetを置きます。Resources.Loadのパスには拡張子を含めません。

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

製品版ではカンマや引用のある値を正しく扱うライブラリへ置き換え、JSON詳細の値を検証し解析例外に対応します。二形式の外部キー整合性（不足・重複ID）とデータ版数、パスを管理します。

## 確認

空ファイル、ヘッダー、短い行、不正な行、Unicode値、対応するJSONがない場合を試します。列更新前後で行数を比較します。本格的なCSVライブラリではエスケープ引用符と複数行セルもテストします。
