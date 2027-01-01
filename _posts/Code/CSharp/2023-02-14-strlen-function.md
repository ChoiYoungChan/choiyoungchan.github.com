---
title:  "[C#] C#에서 문자열 길이 구하는 함수 구현"
excerpt: Implementing function that obtains string length from C#

categories:
  - C Sharp
tags:
  - [C#, string length, C Sharp]

toc: true
toc_sticky: true
 
date: 2023-02-14
last_modified_at: 2027-01-01
---

## C#에서 문자열의 길이가 의미하는 것

C#의 string.Length는 UTF-16 코드 단위의 개수를 반환합니다. C의 strlen처럼 널 문자를 만날 때까지 순회하는 방식과는 다릅니다. ASCII 문자열에는 문자 수와 동일하지만 이모지처럼 보조 평면의 문자는 UTF-16 두 단위이며, 결합 문자가 포함된 경우 사람에게 보이는 글자 수와도 다를 수 있습니다.

![문자열의 코드 단위와 사용자 인식 문자 비교](/assets/images/editorial/csharp-string-length.svg)

## 기본 코드와 직접 구현 비교

```csharp
using System;
using System.Globalization;

class Program
{
    static int CountUtf16(string input)
    {
        if (input == null)
            throw new ArgumentNullException(nameof(input));
        int count = 0;
        foreach (char unit in input) count++;
        return count;
    }

    static void Main()
    {
        string[] samples = { "sampleText", "한글", "😀", "e\u0301" };
        foreach (string s in samples)
        {
            int units = s.Length;
            int manual = CountUtf16(s);
            int elements = new StringInfo(s).LengthInTextElements;
            Console.WriteLine($"{units}, {manual}, {elements}");
        }
    }
}
```

예상 출력은 차례대로 `10, 10, 10`, `2, 2, 2`, `2, 2, 1`, `2, 2, 1`입니다. 기존 실행 화면은 일반 ASCII 예시이며, 위 유니코드 비교는 추가 예제입니다.

![문자열 길이 함수를 실행한 기존 콘솔 결과](https://user-images.githubusercontent.com/40765022/232496467-c76a3cff-8274-40f5-b8cf-ad1a4928b81b.png)

## 복잡도와 실무 활용

string.Length는 저장된 길이를 읽으므로 일반적으로 O(1)입니다. foreach로 직접 구한 길이는 O(n)이며 학습용으로만 의미가 있습니다. UTF-8 전송 바이트 길이가 목적이라면 `System.Text.Encoding.UTF8.GetByteCount(input)`을 사용해야 합니다.

| 목적 | 사용할 값 |
| --- | --- |
| 문자열 인덱스 범위 | Length |
| 화면의 글자 수 제한 | StringInfo 등 텍스트 요소 |
| 파일·네트워크 바이트 제한 | Encoding.GetByteCount |

예를 들어 닉네임을 10글자까지 입력받을 때 이모지를 무조건 두 글자로 처리하면 사용자 경험이 나빠질 수 있습니다. 반면 DB의 바이트 제한과 화면 글자 수는 별도로 확인해야 합니다. 빈 문자열, null, 한글, 이모지, 결합 문자를 각각 테스트합니다. 복잡한 연결 이모지의 텍스트 요소 처리는 .NET 런타임 버전에 따라 차이가 있을 수 있습니다.

[Top](#){: .btn .btn--primary }{: .align-right}
