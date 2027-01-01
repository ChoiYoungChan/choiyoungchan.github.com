---
layout: single
lang: ja
locale: ja-JP
title: "キュー：FIFO、線形配列、連結リスト、リングバッファ"
excerpt: "C++で容量制限付き・動的キューを実装し、空・満杯の境界を確認します。"
description: "C++で容量制限付き・動的キューを実装し、空・満杯の境界を確認します。"
permalink: /ja/data-structure/queue/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-23
last_modified_at: 2027-01-01
---

## キューとは
キューは待ち行列のようなFIFO（先入先出）です。末尾からenqueueし、先頭からdequeue、peekは取り出さず先頭を参照します。任意位置参照はキューの抽象型の操作には含まれません。

## 1. 線形配列キュー
```cpp
#include <array>
#include <optional>
#include <cstddef>

class LinearQueue {
    std::array<int, 100> data{};
    std::size_t front = 0, rear = 0;
public:
    bool enqueue(int value) {
        if (rear == data.size()) return false;
        data[rear++] = value;
        return true;
    }
    std::optional<int> dequeue() {
        if (front == rear) return std::nullopt;
        int result = data[front++];
        if (front == rear) front = rear = 0;
        return result;
    }
};
```
固定配列を左から順に消費し、空になれば位置をリセットします。rearが容量に達すると先頭側の空きをリセットまで再利用できません（要素を移動する場合を除く）。移動はO(n)なので繰り返し利用する固定容量にはリング方式が適します。

## 2. 連結リストキュー
```cpp
#include <list>
#include <optional>

class LinkedQueue {
    std::list<int> data;
public:
    void enqueue(int value) { data.push_back(value); }
    std::optional<int> dequeue() {
        if (data.empty()) return std::nullopt;
        int result = data.front();
        data.pop_front();
        return result;
    }
};
```
項目数に応じて動的に増え、push_backとpop_frontを定数時間で処理して移動がありません。ノード割り当て・参照の負担があり、実メモリによる上限はあります。

## 3. 循環配列キュー
```cpp
#include <array>
#include <optional>
#include <cstddef>
#include <cassert>
#include <iostream>

class RingQueue {
    std::array<int, 3> data{};
    std::size_t front = 0, rear = 0, count = 0;
public:
    bool isFull() const { return count == data.size(); }
    bool isEmpty() const { return count == 0; }
    bool enqueue(int value) {
        if (isFull()) return false;
        data[rear] = value;
        rear = (rear + 1) % data.size();
        ++count;
        return true;
    }
    std::optional<int> dequeue() {
        if (isEmpty()) return std::nullopt;
        int result = data[front];
        front = (front + 1) % data.size();
        --count;
        return result;
    }
};
int main() {
    RingQueue q;
    assert(!q.dequeue());
    assert(q.enqueue(1)); assert(q.enqueue(2)); assert(q.enqueue(3));
    assert(!q.enqueue(4)); // full
    assert(q.dequeue() == 1); assert(q.dequeue() == 2);
    assert(q.enqueue(4)); assert(q.enqueue(5)); // wrap-around
    assert(q.dequeue() == 3); assert(q.dequeue() == 4);
    assert(q.dequeue() == 5); assert(q.isEmpty());
    std::cout << "FIFO verified\n";
}
```
frontとrearを容量の剰余で循環させます。front==rearでもcountで満杯・空を区別します。容量3の例でオーバーフロー、アンダーフロー、折り返し、FIFOをテストします。std::optionalでデータなしと正当な-1を区別します。各操作O(1)、メモリは固定です。満杯なら空きができるか明示的な破棄方針がなければ新しい値を受け取れません。

## 4. 用途と検証
プリンタ、CPU・OSスケジューリング、メッセージ処理、ネットワークパケットに利用します。FIFOで投入しても優先順位や複数ワーカーで完了順は変わる場合があります。容量超過時の待機・拒否・破棄を用途別に定義します。一般的なC++では標準std::queueが便利です。空・満杯遷移、繰り返し循環、正当な負値を検証し、並行処理にはスレッドセーフキューとバックプレッシャーを使用します。
