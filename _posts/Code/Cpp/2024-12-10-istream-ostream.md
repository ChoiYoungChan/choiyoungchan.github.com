---
title:  "[C++] istream/ostream으로 입력 및 출력하는 방법(C++샘플 코드 첨부)"
excerpt: C++ istream, ostream, stream state and formatted I/O

categories:
  - Cpp
tags:
  - [C++, Cpp, istream, ostream, 입출력, Stream]

toc: true
toc_sticky: true
 
date: 2024-12-10
last_modified_at: 2027-01-02 02:45:00 +0900
---

## 개요
---
C++에서는 표준 입출력을 위해 istream과 ostream을 제공합니다. istream은 입력 스트림을 처리하며, ostream은 출력 스트림을 처리합니다. 일반적으로 cin과 cout이 각각 istream과 ostream의 대표적인 객체입니다. 또한, 파일 입출력에서도 ifstream과 ofstream을 사용하여 파일을 읽고 쓸 수 있습니다.<br>
이 두 클래스를 통해 다양한 형태의 데이터를 효율적으로 처리할 수 있으니 익혀두시는것을 추천합니다.
<br><br>

### istream: 입력 스트림의 마법사
---
istream은 입력을 처리하는 스트림 클래스이며, 주로 키보드 입력이나 파일 입력을 다룰 때 사용됩니다. >> 연산자를 이용해 데이터를 읽어오며, 입력이 버퍼에서 제공됩니다.
<br><br>

#### 특징
---
* ```>>```연산자로 여러 개의 데이터를 연속해서 읽을 수 있음
* 공백(공백, 개행, 탭)을 기준으로 데이터를 구분함
* ```getline()```을 사용하면 한 줄 전체를 읽을 수 있음
* ```eof()```, ```fail()```, ```bad()```등의 함수를 사용하여 입력 상태를 확인할 수 있음

### istream 샘플 코드
---
```C++
#include <iostream>
#include <limits>
#include <string>

int main() {
    int number = 0;
    std::string text;
    
    std::cout << "숫자를 입력하세요: ";
    if (!(std::cin >> number)) return 1;
    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n'); // 줄 끝까지 소비
    
    std::cout << "문장을 입력하세요: ";
    std::getline(std::cin, text); // 한 줄 입력
    
    std::cout << "입력된 숫자: " << number << "\n";
    std::cout << "입력된 문장: " << text << "\n";
    
    return 0;
}
```
<br>

### ostream: 출력 스트림의 마법사
---
ostream은 출력을 처리하는 스트림 클래스이며, 주로 콘솔이나 파일로 데이터를 출력할 때 사용됩니다. ```<<```연산자를 이용해 데이터를 출력하며, 출력 스트림 버퍼를 통해 데이터를 전달합니다.
<br><br>

#### 특징
---
* ```<<```연산자로 여러 개의 데이터를 연속해서 출력 가능
* std::endl 또는 \n을 사용하여 줄바꿈 가능
* flush()를 사용하여 출력 버퍼를 강제로 비울 수 있음
* 형식 지정자를 사용하여 출력 형식 조정 가능 (std::hex, std::fixed 등)

### ostream 샘플 코드
---
```C++
#include <iostream>

int main() {
    int a = 10;
    double b = 3.14159;
    
    std::cout << "정수: " << a << "\n";
    std::cout << "실수: " << b << "\n";
    std::cout << "16진수: " << std::hex << a << "\n";
    
    return 0;
}
```
<br>

## 주의사항
---
```cin```을 사용할 때 ```getline()```과 함께 사용하면 ```cin```버퍼 문제를 방지하기 위해 ```cin.ignore()```를 호출하는 것이 좋음.

입력이 실패하면 ```cin.clear()```와 ```cin.ignore()```를 사용하여 오류 상태를 정리할 필요가 있음.

```endl```을 사용하면 자동으로 버퍼가 비워지므로 불필요한 ```endl```사용을 줄이는 것이 성능에 좋음 ("\n"을 선호).
<br>

### 업무에서 사용하는 파일 입출력 예제
---
```C++
#include <iostream>
#include <fstream>
#include <string>

int main() {
    std::ofstream outfile("output.txt"); // 파일 출력 스트림 생성
    if (!outfile) {
        std::cerr << "파일을 열 수 없습니다." << std::endl;
        return 1;
    }
    outfile << "Hello, File!" << std::endl;
    outfile.close();
    
    std::ifstream infile("output.txt"); // 파일 입력 스트림 생성
    if (!infile) {
        std::cerr << "파일을 열 수 없습니다." << std::endl;
        return 1;
    }
    std::string content;
    std::getline(infile, content);
    std::cout << "파일 내용: " << content << "\n";
    infile.close();
    
    return 0;
}
```

![입력 스트림 복구 — oops → failbit — clear + ignore — 42 → getline](/assets/images/editorial/istream-ostream-deep-dive.svg)

*입력 스트림 복구 개념도 (설명용).* 

## 5. 잘못된 입력 후 복구하는 프로그램

숫자를 읽다가 "abc"를 입력하면 failbit가 설정되고 다음 읽기까지 실패한다. clear는 상태를 초기화할 뿐 남아 있는 문자를 제거하지 않는다. ignore의 첫 인자 없이 호출하면 기본적으로 문자 하나만 버리므로 줄 전체를 건너뛰려면 최대 길이와 구분자를 지정한다.

~~~cpp
#include <cassert>
#include <iostream>
#include <limits>
#include <sstream>
#include <string>

int main() {
    std::istringstream in("oops\n42   \nHello world\n");
    int n = 0;
    assert(!(in >> n));
    assert(in.fail());
    in.clear();
    in.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
    assert(in >> n);
    in.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
    std::string text;
    assert(std::getline(in, text));
    assert(n == 42 && text == "Hello world");
    std::cout << n << ": " << text << '\n';
}
~~~

예상 출력은 42: Hello world이다. 실제 stdin에서도 같은 복구 패턴을 적용한다. 파일 끝(EOF)에서는 계속 clear한 후 재시도하지 말고 반복을 종료해야 한다. std::ws는 선행 공백을 모두 건너뛰기 때문에 빈 줄이 의미 있는 입력에는 주의한다.

## 6. 출력 형식과 스트림 상태

~~~cpp
#include <cassert>
#include <iomanip>
#include <sstream>
int main() {
    std::ostringstream out;
    out << std::hex << 255 << ' ' << std::dec << 255 << ' '
        << std::fixed << std::setprecision(2) << 3.14159;
    assert(out.str() == "ff 255 3.14");
}
~~~

std::hex와 fixed 같은 포맷 플래그는 이후 출력에도 유지된다. 로그 작성 중 다른 함수에 동일 ostream을 전달하는 경우 원래 플래그가 필요하면 저장·복구한다. 파일 쓰기 성공은 open뿐 아니라 write/flush/close 실패도 확인해야 한다. [C++ 스트림 상태](https://en.cppreference.com/w/cpp/io/ios_base/iostate.html)

<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
