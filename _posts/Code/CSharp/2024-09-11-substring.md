---
title: "[C#] C#의 Substring사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: Substring

categories:
  - C Sharp
tags:
  - [C#, Substring, 서브스트링, C# 문법]

toc: true
toc_sticky: true
 
date: 2024-09-07
last_modified_at: 2027-01-02 03:40:00 +0900
---

## 개요
---
```Substring```은 C#의 string 클래스에서 제공하는 메서드로, 문자열의 지정된 위치에서 시작하여 지정된 길이만큼의 부분 문자열을 반환합니다. 원본 문자열은 변경되지 않습니다. 전체 범위 또는 빈 범위처럼 새 할당이 생략될 수 있는 경우도 있습니다.<br> 
예를들자면 긴 빵에서 원하는 부분만 잘라내는 것과 같은 원리라고 생각하면 이해하기 쉬우실 겁니다.
<br><br>

### Substring 메서드의 두 가지 형태
---
```Substring``` 메서드는 두 가지 형태를 가지고 있습니다.

* ```Substring(int startIndex)```: 지정된 ```startIndex```부터 문자열의 끝까지 부분 문자열을 반환합니다.
* ```Substring(int startIndex, int length)```: 지정된 ```startIndex```에서 시작하여 length만큼의 부분 문자열을 반환합니다.
<br><br>

### Substring의 활용
---
```Substring```은 다양한 상황에서 유용하게 사용될 수 있습니다.

* 문자열 파싱: 특정 형식의 문자열에서 필요한 데이터 추출 (예: 날짜, 시간, 파일 경로 등)
* 데이터 전처리: 텍스트 데이터에서 불필요한 부분 제거 또는 원하는 부분만 추출
* UI 프로그래밍: 텍스트 박스 등에서 입력된 텍스트의 일부분을 처리
* 파일 이름 또는 경로 처리: 파일 이름에서 확장자 분리, 경로에서 폴더 이름 추출 등

<br>

### Java의 substring과의 차이점
---
Java의 ```substring``` 메서드와 C#의 ```Substring``` 메서드는 유사하지만, 미묘한 차이점이 있습니다. ```Java의 substring(beginIndex, endIndex)```는 ```beginIndex```부터 ```endIndex - 1```까지의 문자열을 반환하는 반면, C#의 ```Substring(startIndex, length)```는 ```startIndex```부터 length개의 문자를 반환합니다. 즉, Java는 끝 인덱스를 exclusive로 취급하고, C#은 길이로 취급합니다. 이 차이점을 명확히 이해하고 사용해야 합니다.

<br>

## 예시 코드
---
```c#
using System;

public class SubstringExample
{
    public static void Main(string[] args)
    {
        string str = "Hello, C# Programming!";

        // Substring(int startIndex) 사용 예시
        string sub1 = str.Substring(7); // 인덱스 7부터 끝까지 추출
        Console.WriteLine(sub1); // 출력: C# Programming!

        // Substring(int startIndex, int length) 사용 예시
        string sub2 = str.Substring(0, 5); // 인덱스 0부터 5개의 문자 추출
        Console.WriteLine(sub2); // 출력: Hello

        string sub3 = str.Substring(7, 2); // 인덱스 7부터 2개의 문자 추출
        Console.WriteLine(sub3); // 출력: C#

        // startIndex가 문자열 길이와 같은 경계는 유효함
        try
        {
            string sub4 = str.Substring(str.Length); // 문자열 길이와 같은 index는 빈 문자열
            Console.WriteLine(sub4.Length); // 0
        }
        catch (ArgumentOutOfRangeException e)
        {
            Console.WriteLine($"Error: {e.Message}"); // 이 catch는 정상 경계에서는 실행되지 않습니다.
        }

        try
        {
            string sub5 = str.Substring(-1); // 음수 index를 넣으면 에러 발생
            Console.WriteLine(sub5);
        }
        catch (ArgumentOutOfRangeException e)
        {
            Console.WriteLine($"Error: {e.Message}"); // 출력: Index and length must refer to a location within the string.
        }

        // length가 startIndex 이후 남은 문자열 길이보다 큰 경우 ArgumentOutOfRangeException 발생
        try
        {
            string sub6 = str.Substring(7, 20); // startIndex 이후 남은 문자열 길이보다 큰 length를 넣으면 에러 발생
            Console.WriteLine(sub6);
        }
        catch (ArgumentOutOfRangeException e)
        {
            Console.WriteLine($"Error: {e.Message}"); // 출력: Index and length must refer to a location within the string.
        }
    }
}
```
<br><br>

![시작 위치와 길이로 반열린 구간을 선택한다.](/assets/images/editorial/csharp-substring-deep-dive.svg)

*시작 위치와 길이로 반열린 구간을 선택한다.*

## 경계값과 유니코드: Length는 무엇을 세는가?

.NET string의 인덱스는 UTF-16 코드 단위 기준이다. 길이 4인 "A😀B"에서 이모지는 두 코드 단위를 점유한다. Substring(1, 1)은 완전한 이모지가 아니라 surrogate 하나만 추출하므로 사용자에게 표시할 글자 수를 제한하는 용도로 사용하면 안 된다.

~~~csharp
using System;
using System.Globalization;

string s = "A😀B";
Console.WriteLine(s.Length);              // 4
Console.WriteLine(s.Substring(1, 2));      // 😀
Console.WriteLine(s.Substring(s.Length).Length); // 0
var elements = StringInfo.ParseCombiningCharacters(s);
Console.WriteLine(elements.Length);       // 3
~~~

범위 조건은 0 ≤ startIndex ≤ Length 및 0 ≤ length ≤ Length-startIndex이다. 마지막에서 길이 0은 정상이며, 마지막에서 길이 1은 예외다. 문자열의 길이가 0이라면 (0,0)도 유효하다.

## 대량 파싱에서의 할당 비용

수십만 줄의 로그에서 숫자 필드를 추출할 때 Substring으로 임시 문자열을 생성하면 GC 부하가 생길 수 있다. C#의 ReadOnlySpan<char>를 지원하는 환경이라면 int.TryParse(line.AsSpan(start,length), out var value)처럼 범위를 참조해 파싱할 수 있다. Span은 원본에 대한 뷰이므로 수명 제한이 있으며 long-lived 저장에는 string이 필요하다. 파일 경로 처리는 구분자나 확장자 예외를 직접 계산하기보다 Path.GetFileName, Path.GetExtension을 사용한다.

- [Microsoft String.Substring API](https://learn.microsoft.com/dotnet/api/system.string.substring)
- [Microsoft StringInfo API](https://learn.microsoft.com/dotnet/api/system.globalization.stringinfo)


[Top](#){: .btn .btn--primary }{: .align-right}
