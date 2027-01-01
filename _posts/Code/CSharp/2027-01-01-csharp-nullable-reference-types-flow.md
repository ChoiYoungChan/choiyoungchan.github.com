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
last_modified_at: 2027-01-02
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

## 외부 데이터의 경계에서 유효성 검사

![null 허용 DTO가 검증된 모델로 변환되는 흐름](/assets/images/editorial/csharp-nullable-flow.svg)

외부 입력을 직접 내부 전역 상태에 저장하지 말고, 예상 가능한 실패를 구분한 다음 non-null 모델로 변환합니다.

~~~csharp
#nullable enable
using System;
record UserDto(string? Name);
record User(string Name);

static class Program
{
    static User ToUser(UserDto dto)
    {
        if (dto.Name is not string name ||
            string.IsNullOrWhiteSpace(name))
            throw new ArgumentException("Name is required");
        return new User(name.Trim());
    }

    static void Main()
    {
        Console.WriteLine(ToUser(new UserDto(" Ada ")).Name);
        try { ToUser(new UserDto(null)); }
        catch (ArgumentException) { Console.WriteLine("Invalid"); }
    }
}
~~~

기대 결과는 Ada, Invalid가 각각 한 줄에 나오는 것입니다. nullable 경고는 프로젝트의 TreatWarningsAsErrors 설정 또는 관련 경고를 오류로 설정해 CI에서 검사할 수 있습니다. 기존 프로젝트에서는 작은 모듈부터 활성화하고 경고 수와 실패 경로를 추적하세요.

### 주의할 경계
- 역직렬화나 오래된 어셈블리는 non-null 선언을 실제로 위반할 수 있습니다.
- string?와 int?는 같은 ? 표기로 보이지만 전자는 nullable 참조 타입 분석, 후자는 `Nullable<int>` 값 타입입니다.
- NotNullWhen(true)는 런타임 검사를 삽입하지 않습니다. true 분기에서 실제로 non-null인지 단위 테스트하세요.

오류와 정상 부재를 모두 빈 문자열로 처리하는 API는 호출자에게 구분할 수단을 없애므로 Try 패턴이나 명확한 오류 타입을 사용하는 편이 좋습니다.

[Top](#){: .btn .btn--primary }{: .align-right}
