---
title:  "[C++] 문자열 함수 (Strlen, strlcpy, strcat, strcmp) 구현하기"
excerpt: Strlen, strlcpy, strcat, strcmp

categories:
  - Cpp
tags:
  - [Programming, c++, Strlen, strlcpy, strcat, strcmp]

toc: true
toc_sticky: true
 
date: 2022-08-11
last_modified_at: 2027-01-02
---

## C 스타일 문자열은 버퍼와 종료 문자를 함께 관리한다

C 문자열은 널 문자(\0)로 종료되는 char 배열입니다. strlen은 널 이전의 바이트 수를 반환합니다. strcpy와 strcat은 대상 용량을 확인하지 않으므로 작은 버퍼로 복사할 때 범위를 벗어날 수 있습니다. strlcpy와 strlcat은 BSD 계열에서 유래한 용량 제한 함수이며 ISO C++의 표준 함수가 아닙니다.

![문자 버퍼의 용량·실제 길이·널 종료](/assets/images/editorial/cpp-cstring-buffer.svg)

## 학습용 제한 복사·연결 및 비교 구현

~~~cpp
#include <cassert>
#include <cstddef>
#include <cstring>

std::size_t my_strlen(const char* s) {
    std::size_t i=0;
    while(s[i] != '\0') ++i;
    return i;
}

std::size_t my_strlcpy(char* dst, const char* src, std::size_t cap) {
    auto len=my_strlen(src);
    if (cap) {
        std::size_t n = len < cap-1 ? len : cap-1;
        for (std::size_t i=0; i<n; ++i) dst[i]=src[i];
        dst[n]='\0';
    }
    return len;
}

std::size_t my_strlcat(char* dst, const char* src, std::size_t cap) {
    std::size_t used=0;
    while (used<cap && dst[used]!='\0') ++used;
    if (used==cap) return cap+my_strlen(src);
    return used+my_strlcpy(dst+used,src,cap-used);
}

int my_strcmp(const char* a, const char* b) {
    while(*a && *a==*b) { ++a; ++b; }
    return static_cast<unsigned char>(*a) -
           static_cast<unsigned char>(*b);
}

int main() {
    char out[5] = {};
    assert(my_strlcpy(out,"abcdef",sizeof(out)) == 6);
    assert(std::strcmp(out,"abcd") == 0);
    char other[6] = "ab";
    assert(my_strlcat(other,"cdef",sizeof(other)) == 6);
    assert(std::strcmp(other,"abcde") == 0);
    assert(my_strlen("") == 0);
    assert(my_strcmp("ab","abc") < 0);
    assert(my_strcmp("abc","abc") == 0);
    assert(my_strcmp("b","a") > 0);
}
~~~

C++17에서 assertion 통과가 예상됩니다. 반환값이 대상 버퍼 용량 이상이면 잘림을 탐지할 수 있습니다. source는 유효하게 널 종료되어 있어야 하고 대상과 겹치지 않아야 합니다. 이 구현은 교육용이며 실제 환경에서는 사용 가능한 검증된 라이브러리를 사용하세요.

## 바이트와 글자 수의 차이

UTF-8 한국어 한 글자는 복수 바이트일 수 있습니다. 문자열을 바이트 기준으로 자르면 문자 경계가 깨질 수 있습니다. C++에서 일반적인 문자열 처리는 std::string과 std::string_view를 활용하고, C API와 통신할 때만 필요한 버퍼 크기와 인코딩을 관리하는 방식이 좋습니다. strcmp는 문자열 동일 여부뿐 아니라 사전식 비교의 부호를 반환합니다. 반환값을 1 또는 -1로 한정해서 비교하면 안 됩니다.

## 경계 테스트를 설계하기

용량 0(쓰기 없음), 용량 1(널 문자만), 원본 길이와 용량이 같은 경우(마지막 한 바이트 잘림), 빈 문자열, 널 종료되지 않은 대상 버퍼를 구분하여 검사합니다. strlen은 대상 용량을 알지 못하므로 널 종료되지 않은 원본에 호출해선 안 됩니다. 길이 계산과 쓰기 크기가 다르다는 점이 제한 복사의 핵심입니다.

[Top](#){: .btn .btn--primary }{: .align-right}
