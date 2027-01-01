---
title:  "[C#] C# 비트 연산 완벽 가이드: 효율적인 데이터 처리 및 시스템 프로그래밍의 핵심"
excerpt: Bitwise Operator

categories:
  - C Sharp
tags:
  - [C#, Bitwise Operator, 비트 연산]

toc: true
toc_sticky: true
 
date: 2025-02-20
last_modified_at: 2027-01-02
---

## 비트 연산은 플래그 및 이진 데이터에 적합합니다

정수의 각 비트를 조작하여 상태를 압축적으로 표현하거나 이진 프로토콜 데이터를 분리할 수 있습니다. 단순히 비트 연산을 쓰면 모든 연산이 빨라진다는 보장은 없으며 컴파일러와 실제 성능을 측정합니다.

![비트 마스크로 확인, 설정, 해제하는 예](/assets/images/editorial/csharp-bitwise-flags.svg)

## 연산자의 기본 성질

| 연산 | 동작 |
|---|---|
| & | 두 비트가 모두 1 |
| \| | 둘 중 하나 이상 1 |
| ^ | 서로 다를 때 1 |
| ~ | 모든 비트 반전 |
| << | 왼쪽 이동 |
| >> | 오른쪽 이동 |

C#에서는 bool에도 &, |, ^와 같은 논리 연산이 정의되지만 int의 비트 연산과 의미가 다릅니다. 정수의 &&, || 같은 단락 연산과 혼동하지 않습니다.

## 예제: 비트 마스크를 확인하고 변경하기

~~~csharp
using System;
[Flags]
enum Permission
{
    None=0,
    Read=1 << 0,
    Write=1 << 1,
    Execute=1 << 2,
    Delete=1 << 3
}
static class Program
{
    static void Main()
    {
        int value=0b1010;
        int mask=0b0100;
        Console.WriteLine((value&mask)!=0); // False
        value |= mask;
        Console.WriteLine(Convert.ToString(value,2)); // 1110
        value &= ~mask;
        Console.WriteLine(Convert.ToString(value,2)); // 1010

        var p=Permission.Read|Permission.Write;
        var required=Permission.Read|Permission.Execute;
        Console.WriteLine((p&required)==required); // False, 전체 권한
        Console.WriteLine((p&required)!=0); // True, 하나 이상
        p |= Permission.Execute;
        Console.WriteLine((p&required)==required); // True
    }
}
~~~

비트 인덱스 0을 최하위 비트로 세면 0b0100은 인덱스 2에 해당합니다. 0b1010에는 그 비트가 없으므로 첫 결과는 False입니다. 복수 권한을 검사할 경우 모든 비트가 필요한지, 하나 이상이면 되는지를 구분합니다. 권한 비트 마스크는 애플리케이션의 상태 표현이며 강제 접근 제어는 실제 서버의 권한 정책으로 수행해야 합니다.

## 시프트와 부호

~~~csharp
int x=-3;
Console.WriteLine(x/2);  // -1, 0 방향으로 절삭
Console.WriteLine(x>>1); // -2, 부호 유지
uint u=0x80000000;
Console.WriteLine(u>>1); // 1073741824
~~~

시프트는 음수의 나눗셈과 항상 일치하지 않습니다. 큰 시프트 횟수는 C#의 피연산자 비트 폭 규칙에 따라 마스킹되므로 예상 범위를 직접 검증하세요. 일부 작은 정수형은 산술 연산 과정에서 int로 승격됩니다. C# 11 이상에서는 >>> 부호 없는 오른쪽 시프트도 지원하므로 언어 버전을 확인합니다.

[Microsoft Learn: 비트 및 시프트 연산자](https://learn.microsoft.com/dotnet/csharp/language-reference/operators/bitwise-and-shift-operators)

[Top](#){: .btn .btn--primary }{: .align-right}
