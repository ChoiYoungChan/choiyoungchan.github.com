---
title: "[C++] std::string_view: 문자열 복사를 줄이면서 수명 오류를 피하는 방법"
excerpt: "C++17 string_view의 비소유 참조, 임시 객체와 dangling view, 파싱 비용 및 AddressSanitizer 검증을 실습합니다."
categories:
  - Cpp
tags:
  - C++
  - string_view
  - Memory
  - C++17
  - AddressSanitizer
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /cpp/cpp-string-view-lifetime/
---

## 복사를 제거하는 것과 소유권을 제거하는 것은 다르다

문자열 일부를 읽거나 HTTP 헤더를 분석할 때 매번 `std::string::substr`로 새 문자열을 만들 필요는 없다. C++17의 `std::string_view`는 원본 문자 배열의 범위를 바라보는 비소유 객체다. 범위를 만들거나 복사하는 것이 저렴하지만, 원본 문자열의 수명을 늘려 주지는 않는다.

| 자료형 | 문자 데이터 소유 | 부분 문자열 |
| --- | --- | --- |
| std::string | 소유 | 새 문자열 생성 |
| std::string_view | 비소유 | 원본 일부를 참조 |
| const char* | 비소유 | 포인터만으로 길이 표현 불가 |

## 1. 복사 없이 key=value 파싱하기

```cpp
#include <cassert>
#include <optional>
#include <string_view>
#include <utility>

using Pair = std::pair<std::string_view, std::string_view>;

std::optional<Pair> parse(std::string_view line) {
    const auto pos = line.find('=');
    if (pos == std::string_view::npos || pos == 0) {
        return std::nullopt;
    }
    return Pair{line.substr(0, pos), line.substr(pos + 1)};
}

int main() {
    const auto result = parse("region=us-east");
    assert(result && result->first == "region");
    assert(result->second == "us-east");
    assert(!parse("region"));
    assert(!parse("=value"));
    assert(parse("key=")->second.empty());
}
```

문자열 리터럴은 정적 저장 기간을 가지므로 이 예제의 반환값은 유효하다. `find`는 최대 입력 길이 n에 비례해 검색하며, view에서 부분 범위를 만드는 작업은 O(1)이다. 반환값을 두 개의 소유 문자열로 만들면 길이에 비례하는 데이터 복사가 추가된다. 따라서 여러 번 참고하는 파싱 경로에서 유용하다.

## 2. 위험한 반환값: 지역 문자열은 함수 밖에 존재하지 않는다

```cpp
#include <string>
#include <string_view>

std::string_view bad() {
    std::string text(100, 'x');
    return std::string_view(text);
}
```

함수가 종료되면 `text`는 파괴된다. 반환된 view는 존재하지 않는 문자를 참조하므로 사용은 정의되지 않은 동작이다. 컴파일에 성공해도 올바른 코드가 아니다.

대신 소유권이 필요하면 반환 타입을 `std::string`으로 바꾸고, 함수 호출자가 원본을 유지하는 경우에만 view를 전달한다. 특히 컨테이너나 비동기 작업에 저장할 때는 원본이 그 시점까지 살아 있는지 판단하기 어렵기 때문에 소유 문자열이 보통 더 적절하다.

## 3. 원본을 수정해도 기존 view가 무효화될 수 있다

```cpp
std::string buffer = "alpha";
std::string_view prefix = buffer;
buffer.append(10000, 'z');
// prefix를 여기에서 읽지 않는다.
// 원본 문자열에서 새 view를 만든다.
prefix = buffer;
```

append 과정에서 메모리 재할당이 일어날 수 있다. 지역 변수의 스코프만 맞추면 된다는 생각은 잘못이다. 문자 저장소가 이동하거나 무효화되지 않는다는 조건도 필요하다.

또한 view의 `data()`는 반드시 널 종료 문자열을 가리키지 않는다. 길이를 전달하지 않는 C API에 넘기려면 소유 문자열로 변환하거나, 원래 API가 길이를 받는지 확인한다.

## 4. 검증 방법

다음과 같이 정상 경로를 컴파일하고 테스트한다.

```sh
g++ -std=c++17 -Wall -Wextra -Wpedantic -g \
    -fsanitize=address,undefined -fno-omit-frame-pointer main.cpp -o main
./main
```

별도의 실패 재현 프로그램에서 위 bad 함수를 호출한 뒤 반환값의 첫 문자를 읽으면 AddressSanitizer가 heap-use-after-free를 검출할 수 있다. 컴파일러 최적화나 실행 환경에 따라 검출 여부는 다를 수 있으며, 진단이 없다고 수명 규칙을 만족한 것은 아니다.

성능은 동일한 입력을 사용해 string 파서와 view 파서의 할당 횟수 및 wall time을 반복 측정한다. 짧은 문자열 최적화가 있는 구현에서는 적은 입력 크기에서 차이가 작을 수 있으므로 실제 서비스 요청 크기도 포함한다.

## 선택 기준

- 함수 호출 범위에서 읽기만 한다면 view.
- 비동기 큐, 캐시, 장기 보존 데이터라면 소유 string.
- 원본의 변경과 함께 제공하는 view라면 무효화 규칙을 문서화.
- 복사 최적화보다 소유권과 수명 계약을 먼저 정한다.


## API 경계에서 view와 소유 문자열 선택

![API 경계에서 view와 소유 문자열 선택](/assets/images/editorial/cpp-cpp-string-view-lifetime-deep-dive.svg)

예를 들어 CSV에 가까운 간단한 쉼표 구분 문자열을 파싱한 뒤 값들을 작업 큐에 저장한다고 가정합니다. 입력 버퍼는 함수 호출 동안만 유효할 수 있으므로 내부 토큰 탐색은 view, 반환 결과는 string으로 선택합니다. 따옴표와 줄바꿈을 허용하는 CSV에는 이 방식 대신 정식 CSV 파서를 사용해야 합니다.

~~~cpp
#include <cassert>
#include <string>
#include <string_view>
#include <vector>
std::vector<std::string> split_owned(std::string_view s) {
    std::vector<std::string> out;
    while (true) {
        auto i=s.find(',');
        out.emplace_back(s.substr(0,i));
        if(i==std::string_view::npos) break;
        s.remove_prefix(i+1);
    }
    return out;
}
int main() {
    auto fields=split_owned(std::string("alpha,,beta,"));
    assert(fields.size()==4 && fields[1].empty() && fields[3].empty());
    std::string input="ABC:DEF";
    std::string_view part(input.data(),3);
    assert(part=="ABC" && part.size()==3);
    assert(part.data()[3]==':'); // not a C string of length 3
    std::string owned(part);
    assert(owned.c_str()[3]=='\0');
}
~~~

빈 필드와 뒤쪽 구분자까지 보존하고 임시 string을 전달해도 반환된 문자열의 수명이 유지됩니다. data() 포인터로 C API에 넘기면 ABC 뒤의 ':'까지 읽을 수 있는 이유는 view 길이 3과 원본 널 종료 위치가 다르기 때문입니다. 길이를 받는 API에만 포인터와 size를 함께 전달하고 널 종료가 필요한 경우 string으로 변환합니다. 블록 메모리 위의 view는 원본 free/realloc 이후 사용해서는 안 됩니다. 속도 비교는 같은 입력·같은 소유권 계약끼리 비교해야 하며, 소유 결과가 필요한 시스템에서 view 반환만 비교하면 불공정합니다.

## 참고 자료

- [C++ 표준 초안: basic_string_view](https://eel.is/c++draft/string.view)
- [Clang AddressSanitizer 문서](https://clang.llvm.org/docs/AddressSanitizer.html)

[Top](#){: .btn .btn--primary }{: .align-right}
