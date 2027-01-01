---
title:  "[C#] C#에서 string 포맷(String Format) 사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: string format in C#

categories:
  - C Sharp
tags:
  - [C#, string format, string 포맷, 문자열 포맷]

toc: true
toc_sticky: true
 
date: 2023-07-07
last_modified_at: 2027-01-01
---

## String.Format의 기본 개념

C# string.Format은 형식 문자열의 자리 표시자에 값과 서식을 적용해 새로운 문자열을 만듭니다. 각 항목은 `{index[,alignment][:formatString]}` 구조입니다. 인덱스는 0부터 시작하고, 정렬 너비와 형식 지정자는 선택적으로 사용합니다.

```csharp
using System;
using System.Globalization;

class Program
{
    static void Main()
    {
        Console.WriteLine(string.Format("Hello, {0}!", "John Doe"));
        Console.WriteLine(string.Format("{0}: {1}/{2}", "Stage", 7, 12));
        Console.WriteLine(string.Format(
            CultureInfo.InvariantCulture, "Price: {0,8:F2}", 1234.5m));
        Console.WriteLine(string.Format("Progress: {0:P1}", 0.58));
    }
}
```

첫 두 줄은 Hello, John Doe!와 Stage: 7/12입니다. 세 번째는 숫자를 소수 둘째 자리까지 고정하고 8자리 폭으로 오른쪽 정렬합니다. 마지막은 현재 문화권에 따라 58.0%와 같은 형태로 표시됩니다.

## 게임 UI에서 포맷 템플릿 사용

스테이지 진행률을 `{0}/{1}`처럼 Inspector에서 편집 가능한 템플릿으로 설정합니다.

![Unity Inspector의 스테이지 텍스트 포맷 설정](https://github.com/ChoiYoungChan/choiyoungchan.github.com/assets/40765022/140f99e1-4dce-452f-a83b-4381559457ed)

```csharp
using UnityEngine;
using UnityEngine.UI;

public class StageHeader : MonoBehaviour
{
    [SerializeField] private Text label;
    [SerializeField] private string template = "{0}/{1}";

    public void Refresh(int cleared, int total)
    {
        if (label != null)
            label.text = string.Format(template, cleared, total);
    }

    void Start() => Refresh(7, 12);
}
```

![두 숫자를 텍스트 서식에 적용한 진행률 표시 결과](https://github.com/ChoiYoungChan/choiyoungchan.github.com/assets/40765022/edbb8592-7214-498e-a9d2-6495cc96037a)

템플릿을 매번 label.text로부터 읽으면 최초 갱신 이후 자리 표시자가 사라집니다. 템플릿을 별도 필드에 보존하는 이유입니다.

## 문자열 보간과 문화권

`$"HP: {hp:F1}"`은 고정된 코드 템플릿을 작성할 때 간결합니다. 외부 번역 파일에서 언어마다 단어 순서가 달라지는 경우 String.Format의 재사용 가능한 템플릿이 유용합니다. 금액·소수점·날짜는 UI에서 사용자 문화권, 기계용 데이터에서는 InvariantCulture를 명시하는 등 의도에 맞게 선택합니다.

존재하지 않는 인덱스나 잘못된 괄호는 FormatException을 발생시킵니다. 문자 그대로 중괄호를 출력하려면 형식 문자열에서 두 개로 이스케이프해야 합니다. 번역 문구를 검수할 때 자리 표시자의 보존 여부를 자동으로 비교하는 것이 좋습니다.

[Top](#){: .btn .btn--primary }{: .align-right}
