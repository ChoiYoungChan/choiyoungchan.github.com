---
layout: single
lang: ja
locale: ja-JP
title: "Pythonファイル入出力：読み込み・書き込み・CSV・バイナリ"
excerpt: "openのモード、確実なクローズ、逐次テキスト処理、CSVとバイナリI/Oを学びます。"
description: "openのモード、確実なクローズ、逐次テキスト処理、CSVとバイナリI/Oを学びます。"
permalink: /ja/python/file/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## ファイルによる永続的なデータ管理

ファイル入出力は開く、読み書きする、資源を解放する操作から成ります。例外時にもクローズできるコンテキストマネージャーを優先します。

## 1. open()とモード

関数シグネチャは次のとおりです。

```text
open(file, mode='r', buffering=-1, encoding=None, errors=None, newline=None, closefd=True, opener=None)
```

fileはパスなどを指定します。modeはr（既定の読込）、w（書込、既存内容削除）、a（追記）、x（排他的作成）、b（バイナリ）、t（テキスト）、+（読み書き修飾）があります。テキストでは形式に応じてUTF-8などの文字コードを指定します。

```python
with open("my_file.txt", "w", encoding="utf-8") as f:
    f.write("一行目\n二行目\n")
```

## 2. read・readline・readlines

```python
with open("my_file.txt", "r", encoding="utf-8") as f:
    print(f.read())
with open("my_file.txt", "r", encoding="utf-8") as f:
    print(f.readline())
with open("my_file.txt", "r", encoding="utf-8") as f:
    print(f.readlines())
```

read()は残り全部、readline()は一行、readlines()は行のリストを取得します。大容量ファイルは一行ずつ反復するとメモリを節約できます。

## 3. write・writelines

```python
with open("my_file.txt", "w", encoding="utf-8") as f:
    f.write("Hello, World!\n")
    f.writelines(["Line 1\n", "Line 2\n"])
```

writelinesは改行を自動挿入しません。wは既存内容を消すため保存が必要ならバックアップを用意します。

## 4. closeとwith

```python
f = open("my_file.txt", "r", encoding="utf-8")
# ファイルを処理
f.close()
```

明示的なcloseは正常経路で動作しますが、withは例外時も解放します。

```python
with open("my_file.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)
```

## 5. 活用例

### テキスト変換

```python
with open("input.txt", "r", encoding="utf-8") as input_file, open("output.txt", "w", encoding="utf-8") as output_file:
    for line in input_file:
        output_file.write(line.upper())
```

入力・出力は異なるパスを使用し、元ファイルを意図せず消さないようにします。

### CSV

```python
import csv

with open("data.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Name", "Age", "City"])
    writer.writerow(["John", "30", "New York"])

with open("data.csv", "r", newline="", encoding="utf-8") as f:
    for row in csv.reader(f):
        print(row)
```

CSVでは区切り文字や改行を含む引用フィールドがあるため、手動splitではなくcsvを利用します。

## 6. バイナリファイル

```python
with open("image.jpg", "rb") as f:
    image_data = f.read()

with open("image_copy.jpg", "wb") as f:
    f.write(image_data)
```

バイナリストリームはbytesを読み書きし、文字コードを指定しません。この例は画像全体を読み込みますが、大きいファイルではチャンク処理やshutil.copyfileobjを使います。

## 7. 練習

読み込む前にテスト入力を作成します。非ASCII文字の往復変換、バイナリのハッシュ一致を検証し、FileNotFoundError、アクセス権限、UnicodeDecodeErrorを入力境界で処理します。

## 参考資料

- [Pythonファイルの読み書き](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files)
