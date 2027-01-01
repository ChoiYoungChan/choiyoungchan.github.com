---
layout: single
lang: en
locale: en-US
title: "Python file I/O: reading, writing, CSV and binary data"
excerpt: "Understand open modes, safe file closure, streaming text, CSV and binary I/O."
description: "Understand open modes, safe file closure, streaming text, CSV and binary I/O."
permalink: /en/python/file/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## Persistent data through files

File I/O opens a file, reads or writes content, and releases resources. Prefer a context manager to ensure closure even when an error occurs.

## 1. open() and modes

The function signature is:

```text
open(file, mode='r', buffering=-1, encoding=None, errors=None, newline=None, closefd=True, opener=None)
```

file may be a path; mode includes r (read, default), w (write, truncate), a (append), x (exclusive creation), b (binary), t (text) and + (read/write modifier). Text mode accepts encoding; specify UTF-8 when the file format calls for it.

```python
with open("my_file.txt", "w", encoding="utf-8") as f:
    f.write("First line\nSecond line\n")
```

## 2. read, readline and readlines

```python
with open("my_file.txt", "r", encoding="utf-8") as f:
    print(f.read())
with open("my_file.txt", "r", encoding="utf-8") as f:
    print(f.readline())
with open("my_file.txt", "r", encoding="utf-8") as f:
    print(f.readlines())
```

read() gets all remaining content, readline() gets one line, readlines() makes a list. Reading large files by iteration avoids holding all lines in memory.

## 3. write and writelines

```python
with open("my_file.txt", "w", encoding="utf-8") as f:
    f.write("Hello, World!\n")
    f.writelines(["Line 1\n", "Line 2\n"])
```

writelines does not automatically insert newlines. Mode w truncates, so make a backup when preserving an existing file matters.

## 4. close and with

```python
f = open("my_file.txt", "r", encoding="utf-8")
# Process the file
f.close()
```

Explicit close works on the ordinary path, but with protects against exceptions.

```python
with open("my_file.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)
```

## 5. Use cases

### Transform a text file

```python
with open("input.txt", "r", encoding="utf-8") as input_file, open("output.txt", "w", encoding="utf-8") as output_file:
    for line in input_file:
        output_file.write(line.upper())
```

Use distinct input and output paths or risk truncating the source.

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

CSV supports quoted fields containing delimiters and newlines; use csv rather than splitting by commas manually.

## 6. Binary files

```python
with open("image.jpg", "rb") as f:
    image_data = f.read()

with open("image_copy.jpg", "wb") as f:
    f.write(image_data)
```

Binary streams read and write bytes; do not supply a text encoding. This example loads the whole image. For larger files, copy in chunks or use shutil.copyfileobj.

## 7. Practice

Create test input before reading it. Verify a text round trip with non-ASCII data and compare binary files by hash. Handle FileNotFoundError, permission errors and UnicodeDecodeError at appropriate input boundaries.

## Reference

- [Python reading and writing files](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files)
