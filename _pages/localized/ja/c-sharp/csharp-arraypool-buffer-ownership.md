---
layout: single
lang: ja
locale: ja-JP
title: "C# ArrayPool：繰り返し割り当てを減らすバッファ所有権"
excerpt: "Rent/Returnの契約、有効長、例外安全性、再利用バッファの落とし穴を実装で理解する。"
description: "Rent/Returnの契約、有効長、例外安全性、再利用バッファの落とし穴を実装で理解する。"
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /ja/c-sharp/csharp-arraypool-buffer-ownership/
---

ネットワークやファイル処理のループで一時配列を何度も確保すると、割り当て量やGC負荷が増える場合がある。ArrayPoolはバッファを再利用するための仕組みだが、性能以前に所有権の規則を理解する必要がある。

![Rent/Returnの契約、有効長、例外安全性、再利用バッファの落とし穴を実装で理解する。](/assets/images/coding/2027-01-02-csharp-arraypool-buffer-ownership-ja.svg)

## 1. 借りた配列の長さは要求長とは限らない

Rent(n)は少なくともn要素の配列を返す。要求より大きいことや以前の値が残っていることがある。入力の実際の長さにSpanを切り出し、配列全体をネットワークやファイルへ送らない。借り手がReturnまで配列を所有し、返却後はアクセスしない。

同じプールへ正確に一度返す。try-finallyを使えば例外時にも返却できる。機密データにはclearArrayを検討するが、プールが配列を保持する場合のクリアであり、完全な消去方針の代替ではない。

## 2. 実行例（.NET 6以降のコンソール）

dotnet new consoleで作成したプロジェクトのProgram.csを置き換える。より長い配列を借りてもチェックサムには実際の4バイトだけが使われる。

```csharp
using System;
using System.Buffers;

static int SumChunk(ReadOnlySpan<byte> input)
{
    byte[] rented = ArrayPool<byte>.Shared.Rent(input.Length);
    try
    {
        Span<byte> buffer = rented.AsSpan(0, input.Length);
        input.CopyTo(buffer);
        int checksum = 0;
        foreach (byte b in buffer)
            checksum += b;
        return checksum;
    }
    finally
    {
        ArrayPool<byte>.Shared.Return(rented, clearArray: true);
    }
}

Console.WriteLine(SumChunk(new byte[] { 1, 2, 3, 4 }));
```

**期待される出力**

```text
10
```

## 3. 非同期処理と所有権

借りた配列を別スレッドへ渡し、その利用が終わる前に元のfinallyで返却すると、別の処理に貸し出された配列を参照する危険がある。同期処理ならSpanで有効範囲を限定し、非同期処理ならawaitの完了後に返すか、所有権移譲の型を明確に定義する。Spanはref structであり、処理の中断点をまたいで保持する設計には向かない。

共有プール自体がスレッドセーフでも、個々の配列に対する同時アクセスを保証するものではない。各処理で独立したバッファを持つか、必要な同期を行う。

## 4. 導入する前の測定とテスト

- 割り当てが本当にボトルネックかをプロファイラで確かめ、ウォームアップ後の割り当て量・スループット・遅延を比較する。
- 小さな配列では通常の生成の方が管理や初期化の負担が少ない場合がある。
- 例外、キャンセル、早期returnでも返却が一度だけ行われることを確認する。
- 空の入力、要求より大きな配列、機密データの消去方針をテストする。

ArrayPoolはメモリ寿命を管理する道具である。割り当てが問題でなければ、通常の配列の方が単純で扱いやすい。

## 参考資料

- [C# / ArrayPool](https://learn.microsoft.com/dotnet/api/system.buffers.arraypool-1)
