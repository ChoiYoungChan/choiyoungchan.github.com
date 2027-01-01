---
title: "[C#] Nullable Reference Types와 null 상태 분석 실전"
excerpt: "C#의 string?, null 검사, NotNullWhen을 이용해 nullable API 계약을 표현하고 역참조를 예방합니다."
categories:
  - "C Sharp"
tags:
  - "C#"
  - "nullable"
  - "null"
  - "정적 분석"
toc: true
toc_sticky: true
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01 10:11:01 +0900
permalink: /c-sharp/csharp-nullable-reference-types-flow/
---

## null 검사만 늘려도 충분할까?

C#에서 API가 반환하는 문자열이 없을 수도 있는데 모든 호출자가 그 사실을 기억하기는 어렵다. nullable reference types는 참조의 null 허용 의도를 타입 선언에 표시하고 컴파일러가 경고로 추적하도록 만든다. 런타임에서 null을 금지하는 별도 객체로 바뀌는 것은 아니다.

## 1. 반환 계약을 명시한다

```csharp
#nullable enable
using System;
using System.Collections.Generic;
using System.Diagnostics.CodeAnalysis;

static class Program
{
    static bool TryGetName(Dictionary<int, string> data,
        int id, [NotNullWhen(true)] out string? name)
    {
        if (data.TryGetValue(id, out var value) &&
            !string.IsNullOrWhiteSpace(value))
        {
            name = value;
            return true;
        }
        name = null;
        return false;
    }

    static void Main()
    {
        var users = new Dictionary<int,string> { [1] = "Ada" };
        Console.WriteLine(TryGetName(users, 1, out var name)
            ? name.Length : 0);
        Console.WriteLine(TryGetName(users, 2, out var other)
            ? other.Length : 0);
    }
}
```

.NET SDK의 콘솔 프로젝트에서 실행하면 3, 0이 각 줄에 출력된다. NotNullWhen(true)은 true일 때 out 값이 null이 아니라고 컴파일러에게 약속한다. 구현이 그 약속을 지키지 않으면 여전히 런타임 오류가 날 수 있다.

## 2. 비교: ?, ??, !

| 표현 | 의미 |
|---|---|
| string? | null 허용 의도 |
| value?.Length | null이면 null을 반환 |
| value ?? "기본값" | null일 때 기본값 사용 |
| value! | 컴파일러 경고 억제, 검사 추가 없음 |

null-forgiving 연산자(!)를 경고마다 붙이면 분석의 가치가 사라진다. 외부 JSON, DB, 레거시 라이브러리 등 실제 값이 들어오는 경계에서 유효성을 확인하고 내부 모델은 가능한 한 non-null로 유지한다.

## 3. 기존 프로젝트 적용 순서

프로젝트 단위로 Nullable을 enable하고, 경고를 곧바로 무시하기보다 DTO와 서비스 반환 계약부터 수정한다. null이 정상적인 상태인지(사용자 없음) 아니면 오류인지(필수 설정 누락) 구분한다. 두 경우에 같은 빈 문자열을 반환하면 장애가 숨겨질 수 있다.

## 참고

- [Microsoft Learn: Nullable reference types](https://learn.microsoft.com/ko-kr/dotnet/csharp/language-reference/builtin-types/nullable-reference-types)
