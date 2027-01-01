---
layout: single
lang: ja
locale: ja-JP
title: "Pythonモジュールとパッケージ：コード構成・import・再利用"
excerpt: "モジュール作成、名前のimport、標準・外部ライブラリとパッケージ構成を学びます。"
description: "モジュール作成、名前のimport、標準・外部ライブラリとパッケージ構成を学びます。"
permalink: /ja/python/module/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## モジュールでPythonコードを整理する

モジュールには関数、クラス、値を含められ、通常は.pyファイルで作ります。論理的な境界、独自の名前空間、コード再利用が可能になります。

## 1. モジュールを作る

my_module.pyとして保存します。

```python
# my_module.py
def greet(name):
    """挨拶を出力する。"""
    print(f"こんにちは、{name}さん！")

pi = 3.14159
```

## 2. 別ファイルからimport

### モジュール全体をimport

```python
import my_module

my_module.greet("Alice")  # 出力: こんにちは、Aliceさん！
print(my_module.pi)       # 出力: 3.14159
```

### 別名を付ける

```python
import my_module as mm

mm.greet("Bob")    # 出力: こんにちは、Bobさん！
print(mm.pi)       # 出力: 3.14159
```

### 特定の名前のみimport

```python
from my_module import greet, pi

greet("Charlie")  # 出力: こんにちは、Charlieさん！
print(pi)         # 出力: 3.14159
```

from module import *は名前の由来を分かりにくくします。公開名は__all__や命名規則に左右されるので通常のアプリコードでは避けます。

## 3. 標準ライブラリ

mathは数学関数、randomは疑似乱数、datetimeは日時、osはOS操作、sysはインタープリタ情報を提供します。

```python
import math

print(math.sqrt(16))  # 出力: 4.0
```

セキュリティ用トークンにはrandomではなくsecretsを使います。

## 4. 外部ライブラリの導入

利用する仮想環境のPythonで実行します。

```bash
python -m pip install requests
```

```python
import requests

response = requests.get("https://www.google.com", timeout=10)
print(response.status_code)  # 応答があればステータスコード
```

HTTP応答は常に200とは限らないため、通信エラーや失敗ステータスを処理します。

## 5. 自作モジュールの再利用とパッケージ

calculator.pyとして保存します。

```python
# calculator.py
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
```

別スクリプトでimportします。

```python
import calculator

print(calculator.add(10, 5))     # 出力: 15
print(calculator.subtract(10, 5)) # 出力: 5
```

通常のパッケージは__init__.pyと一つ以上のモジュールを持ちます。

```
my_package/
    __init__.py
    module1.py
    module2.py
```

Pythonは__init__.pyなしの名前空間パッケージもサポートします。通常のパッケージの初期化ファイルは空でも構いません。実行するデモはif __name__ == "__main__"で保護してimport時に動かないようにします。

## 6. 練習

二つのサンプルファイルを同じフォルダに置き、import側を実行します。math.pyやrequests.pyという名前はライブラリを隠す恐れがあります。再現性が必要な環境では依存関係のバージョンを管理します。

## 参考資料

- [Pythonモジュール](https://docs.python.org/3/tutorial/modules.html)
- [Python仮想環境](https://docs.python.org/3/tutorial/venv.html)
