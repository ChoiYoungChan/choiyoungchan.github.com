---
title:  "[C++] Atoi함수 구현"

categories:
  - Cpp
tags:
  - [Programming, c++, Atoi, Cpp]

toc: true
toc_sticky: true
 
date: 2022-08-08
last_modified_at: 2027-01-02
---

## Atoi: 문자열 앞부분을 정수로 변환하는 원리

C의 atoi는 문자열 앞의 공백을 건너뛰고 선택적 부호 하나를 읽은 뒤 연속한 십진 숫자를 정수로 바꿉니다. '0' 문자의 값과 차이를 이용해 숫자의 값을 구하고 이전 결과에 10을 곱해 다음 자리수를 붙입니다. 단, 정수로 표현할 수 없는 범위는 atoi에서 정의되지 않은 동작이 될 수 있고, 변환 실패와 숫자 0을 구분하기 어렵습니다.

![공백과 부호를 처리한 뒤 숫자를 누적하는 과정](/assets/images/editorial/atoi-parse.svg)

## 안전한 학습용 구현

다음 코드는 int 범위를 넘지 않도록 누적 직전 검사하며 유효한 숫자가 없으면 nullopt를 돌려줍니다. 표준 atoi의 오류 처리 방식과 달리 선택형 반환을 사용하는 설명용 파서입니다.

~~~cpp
#include <cassert>
#include <limits>
#include <optional>
#include <string_view>

std::optional<int> parse_int_prefix(std::string_view s) {
    std::size_t i = 0;
    while (i < s.size() &&
           (s[i]==' ' || (s[i]>='\t' && s[i]<='\r'))) ++i;
    bool neg = false;
    if (i < s.size() && (s[i]=='+' || s[i]=='-'))
        neg = s[i++] == '-';
    if (i == s.size() || s[i]<'0' || s[i]>'9') return std::nullopt;

    using U = unsigned int;
    const U limit = neg
        ? U(0) - static_cast<U>(std::numeric_limits<int>::min())
        : static_cast<U>(std::numeric_limits<int>::max());
    U value = 0;
    for (; i < s.size() && s[i]>='0' && s[i]<='9'; ++i) {
        U digit = static_cast<U>(s[i]-'0');
        if (value > (limit-digit)/10) return std::nullopt;
        value = value*10 + digit;
    }
    if (neg && value == limit) return std::numeric_limits<int>::min();
    return neg ? -static_cast<int>(value) : static_cast<int>(value);
}

int main() {
    assert(parse_int_prefix("  -42kg") == -42);
    assert(parse_int_prefix("+007") == 7);
    assert(parse_int_prefix("0") == 0);
    assert(!parse_int_prefix("+"));
    assert(!parse_int_prefix("word"));
    assert(!parse_int_prefix("999999999999999999999999"));
}
~~~

C++17 이상에서 실행합니다. 입력 앞부분만 허용하는 파서이므로 "42kg"도 42가 됩니다. 숫자만 입력되어야 하는 폼이라면 파싱이 끝난 위치까지 검사해 뒤의 문자를 거절해야 합니다.

## 표준 라이브러리를 선택하는 기준

| API | 특징 |
|---|---|
| atoi | 오류 검출이 빈약한 레거시 방식 |
| strtol | 끝 포인터와 ERANGE를 통한 오류 확인 |
| from_chars(C++17) | 로캘 독립, 반환 위치 및 오류 코드, 앞 공백/플러스 부호는 자동 처리하지 않음 |

실제 주문 수량에는 범위 검사뿐 아니라 전체 입력을 소비했는지 검사합니다. 예를 들어 from_chars의 결과 ptr이 범위의 끝인지 확인합니다. 불필요한 동적 배열 할당이나 직접 만든 ASCII 변환 코드보다 검증된 라이브러리를 우선하세요.

## 이전 예제 실행 화면
![부호 없는 입력 결과의 기존 실행 화면](https://user-images.githubusercontent.com/40765022/183655415-9292426b-85e0-4f5a-8a85-b8de01a3104e.png)
![음수 입력 결과의 기존 실행 화면](https://user-images.githubusercontent.com/40765022/183655481-86186eb4-456a-4023-b893-16bd89c724e0.png)

위 화면은 원래 Atoi 구현의 출력 예시이며 개선 구현의 경계 테스트와는 다릅니다.

[Top](#){: .btn .btn--primary }{: .align-right}
