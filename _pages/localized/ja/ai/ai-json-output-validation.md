---
layout: single
lang: ja
locale: ja-JP
title: "LLMのJSON応答を検証する：Pythonで構造化出力を処理する方法"
excerpt: "AIが返すJSONを保存する前に構文、必須項目、型、値の範囲を検証します."
description: "AIが返すJSONを保存する前に構文、必須項目、型、値の範囲を検証します."
permalink: /ja/ai/ai-json-output-validation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 20:11:47 +0900
---

## AIの応答をデータとして使う際の問題

LLMで問い合わせを分類したり、文章から情報を抽出したりすると反復業務を減らせます。しかしプロンプトでJSON形式を指定しても項目が欠けたり型が変わったりします。優先度を1～5の整数で定義したのに「高」という文字列が返れば後続処理が失敗します。

**JSONの解析成功と業務データの妥当性は別です。** 出力契約を定義し、検証してから業務ロジックへ渡します。

## 1. 出力契約を定義する

| 項目 | 規則 |
| --- | --- |
| category | billing、support、other のいずれか |
| priority | 1～5の整数 |
| summary | 空白でない文字列、最大200文字 |
| 追加項目 | 許可しない |

AI API がJSON Schemaに基づく構造化出力をサポートする場合、スキーマを渡せます。ただし業務上の意味の検証は別途必要です。

## 2. Python標準ライブラリで実装

json.loads() はJSON文字列をPythonオブジェクトに変換します。変換成功は上記の規則を満たすことを意味しません。

```python
import json

def validate_reply(raw: str) -> dict:
    if len(raw.encode("utf-8")) > 10_000:
        raise ValueError("Response too large")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON") from exc

    if not isinstance(data, dict):
        raise ValueError("Expected an object")
    if set(data) != {"category", "priority", "summary"}:
        raise ValueError("Unexpected or missing field")
    if data["category"] not in ("billing", "support", "other"):
        raise ValueError("Invalid category")

    priority = data["priority"]
    if type(priority) is not int or not 1 <= priority <= 5:
        raise ValueError("Invalid priority")

    summary = data["summary"]
    if not isinstance(summary, str):
        raise ValueError("Summary must be a string")
    if not summary.strip() or len(summary) > 200:
        raise ValueError("Invalid summary length")
    return data
```

type(priority) is int を使用する理由は Python の bool が int のサブクラスであるためです。isinstance(True, int) は True になるので厳密な整数検証では真偽値を除外します。サイズ制限によって過大な文字列の解析も防ぎます。

## 3. 正常入力と異常入力を比較

同じファイルの末尾に次のコードを追加して実行します。

```python
samples = [
    '{"category":"support","priority":3,"summary":"ログインエラー"}',
    '{"category":"support","priority":"3","summary":"ログインエラー"}',
    '{"category":"billing","priority":9,"summary":"決済の問い合わせ"}',
    '{"category":"other","priority":true,"summary":"問い合わせ"}',
    '{"category":"support","priority":1}'
]

for sample in samples:
    try:
        print("OK", validate_reply(sample))
    except ValueError as exc:
        print("ERROR", exc)
```

期待される出力：

```text
OK {'category': 'support', 'priority': 3, 'summary': 'ログインエラー'}
ERROR Invalid priority
ERROR Invalid priority
ERROR Invalid priority
ERROR Unexpected or missing field
```

2番目はJSON構文として正しくても文字列なので契約違反です。4番目も正常なJSON真偽値ですが、業務上の優先度には適しません。

## 4. エラー処理

- 構文・構造のエラー：可能なら構造化出力と回数を制限した再試行。
- 業務規則の不一致：値を推測せず失敗を記録。
- 事実確認：形式が合っていても原資料と照合。
- 決済・データ変更：未検証モデル出力を直接実行命令として扱わない。

項目検証は当該契約のみを確認します。JSONキー重複などすべての問題を防ぐ汎用JSON Schema検証器ではありません。規模が大きくなれば専用のスキーマ検証ツールを検討します。

## 要点

AIの生成とアプリの検証・保存を分離すると、失敗を発見し原因を追いやすくなります。繰り返し呼び出してエラーを隠すのではなく、契約と失敗処理を設計しましょう。

- [Python公式ドキュメント: json](https://docs.python.org/3/library/json.html)
- [AI生成コードの検証：Git diffと単体テスト](/ai/ai-coding-git-diff-test/)
