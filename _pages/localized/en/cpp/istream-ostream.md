---
layout: single
lang: en
locale: en-US
title: "C++ istream and ostream: console input, formatting and file I/O"
excerpt: "Read validated tokens and lines, format output and manage file streams correctly."
description: "Read validated tokens and lines, format output and manage file streams correctly."
permalink: /en/cpp/istream-ostream/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-10
last_modified_at: 2027-01-01
---

## Standard streams in C++

istream processes input and ostream processes output; cin and cout are the familiar standard objects. File streams ifstream and ofstream provide corresponding input/output over files. The stream abstraction allows reusable APIs over different sources and destinations.

## 1. Input streams

The extraction operator >> reads formatted values and can be chained. Formatted extraction of numbers and words usually skips whitespace. getline reads a whole line, including embedded spaces, until its delimiter. Inspect stream state via eof(), fail() and bad(), or use the stream in a Boolean context.

After reading a number with >>, a newline or other characters can remain in the stream. A bare ignore() consumes just one character; it does not reliably discard the entire rest of the line. Use ignore(max streamsize, '\n') when switching deliberately to reading the next line. On invalid formatted input, clear() resets failure flags before ignoring unwanted input; it does not repair underlying I/O errors.

## 2. Output streams

The insertion operator << chains output. '\n' inserts a newline; std::endl inserts a newline and flushes. flush() requests buffer flushing explicitly, though that is not a disk durability guarantee. Formatting manipulators include std::hex, std::dec, std::fixed and std::setprecision. Some formatting flags persist, so restore them when appropriate.

## 3. Console and file example

```cpp
#include <iostream>
#include <fstream>
#include <string>
#include <limits>
#include <iomanip>

int main() {
    int number;
    std::string text;

    std::cout << "Enter an integer: ";
    if (!(std::cin >> number)) {
        std::cin.clear();
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
        std::cerr << "Invalid integer\n";
        return 1;
    }

    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
    std::cout << "Enter a sentence: ";
    if (!std::getline(std::cin, text)) return 1;

    std::cout << "Integer: " << number << '\n';
    std::cout << "Sentence: " << text << '\n';
    std::cout << "Hex: " << std::hex << number << std::dec << '\n';
    std::cout << "Decimal: " << std::fixed << std::setprecision(2) << 3.14159 << '\n';

    {
        std::ofstream outfile("output.txt");
        if (!outfile) { std::cerr << "Cannot open output\n"; return 1; }
        outfile << "Hello, File!\n";
        outfile.close();
        if (!outfile) { std::cerr << "Write failed\n"; return 1; }
    }

    std::ifstream infile("output.txt");
    std::string content;
    if (!std::getline(infile, content)) {
        std::cerr << "Cannot read file\n";
        return 1;
    }
    std::cout << "File content: " << content << '\n';
}
```

For input 10 followed by "Hello world", the program reports 10, the full sentence, hexadecimal a, decimal 3.14, and File content: Hello, File!. It verifies the input and file states. The file output stream is closed explicitly to inspect delayed errors; RAII still closes files on ordinary scope exit. The input stream reads the line and is automatically destroyed.

## 4. Practical pitfalls

Test invalid numeric input, empty lines, trailing spaces, missing files and write permission failures. Avoid loops based solely on !eof(); test whether extraction itself succeeds. Avoid unnecessary fflush-style behavior through repeated std::endl where it is not required. Reusable functions can accept std::istream& or std::ostream& rather than hard-coding cin or cout; tests can then pass an istringstream/ostringstream.
