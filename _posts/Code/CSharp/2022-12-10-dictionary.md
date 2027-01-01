---
title:  "[C#] C#에서 Dictionary사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: C# 에서 사용하는 Dictionary란

categories:
  - C Sharp
tags:
  - [C#, Dictionary, 연관 배열, 사전형]

toc: true
toc_sticky: true
 
date: 2022-12-10
last_modified_at: 2027-01-02 03:15:00 +0900
---

## Dictionary란?
--- 
Key와 Value 세트로 다루는 연관 배열로 인덱스 번호 대신 Key라는 값을 이용하여 Value라는 값을 취득하는 형식입니다. (Key는 중복 사용 불가)<br>

List와 비슷하지만 다른점이라면 List는 인덱스 번호로 요소의 값을 취득하는데 비해<br>
Dictionary는 상기와 같이 Key값을 이용하여 Value를 취득하므로 숫자, 문자열을 키로 지정하여 세트의 값을 취득하여 사용할 수 있습니다.<br>
따라서 항목과 값이 세트 데이터로서 다루어질 필요가 있을 경우 Dictionary 형을 이용합니다.
<br><br>


## 예제
--- 

정의
3가지 방법이 있으며 아래와 같습니다.

```c#
var 오브젝트명 = new Dictionary<Key데이터형, Value데이터형>();
``` 

```c#
Dictionary<Key데이터형, Value데이터형> 오브젝트명 = new Dictionary<Key데이터형, Value데이터형>();
``` 

```c#
// 초기화도 같이 하는 방법
var 오브젝트명 = new Dictionary<Key데이터형, Value데이터형>()
    {
        {Key0, Value0},
        {Key1, Value1}
    };
``` 

<br>

### 데이터 추가 및 Key로 Value를 출력

```c#
using System;
using System.Collections.Generic;
namespace test
{
    class MainClass
    {
        public static void Main(string[] args)
        {
            var _dictionary = new Dictionary<int, string>();

            // input data to use Add
            _dictionary.Add(1, "Dog");
            _dictionary.Add(2, "Honey Badger");
            _dictionary.Add(3, "Cat");

            Console.WriteLine("Export Dictionary");
            foreach (KeyValuePair<int, string> _value in _dictionary)
            {
                Console.WriteLine("[{0} : {1}]", _value.Key, _value.Value);
            }
        }
    }
}
```

####  출력 예시 (순서는 계약상 보장되지 않음)

```
Export Dictionary
[1 : Dog]
[2 : Honey Badger]
[3 : Cat]
```
<br>

### Key 또는 Value만 출력

```c#
using System;
using System.Collections.Generic;
namespace test
{
    class MainClass
    {
        public static void Main(string[] args)
        {
            var _dictionary = new Dictionary<int, string>();

            // input data to use Add
            _dictionary.Add(1, "Dog");
            _dictionary.Add(2, "Honey Badger");
            _dictionary.Add(3, "Cat");

            // show only keys
            foreach (int _key in _dictionary.Keys)
            {
                Console.WriteLine("{0}", _key);
            }


            // show only values
            foreach (string _value in _dictionary.Values)
            {
                Console.WriteLine("{0}", _value);
            }
        }
    }
}
```

#### 출력 예시 (열거 순서는 계약상 보장되지 않음)

```
1
2
3
Dog
Honey Badger
Cat
```
<br>

### Key 또는 Value를 검색

```c#
using System;
using System.Collections.Generic;
namespace test
{
    class MainClass
    {
        public static void Main(string[] args)
        {
            var _dictionary = new Dictionary<int, string>();

            // input data to use Add
            _dictionary.Add(1, "Dog");
            _dictionary.Add(2, "Honey Badger");
            _dictionary.Add(3, "Cat");

            Console.WriteLine("searching Key");
            // searching key
            int _key = 1;
            if (_dictionary.ContainsKey(_key)) {
                Console.WriteLine("{0}is already using as key", _key);
            } else {
                Console.WriteLine("[{0}is not using as key", _key);
            }

            Console.WriteLine("searching Value");
            // searching Value
            string _value = "Dog";
            if (_dictionary.ContainsValue(_value))  {
                Console.WriteLine("{0} is already exist", _value);
            } else {
                Console.WriteLine("[{0} is not exist", _value);
            }
        }
    }
}
```

#### build result

```
searching Key
1is already using as key
searching Value
Dog is already exist
```

![Dictionary 키 — SKU-A: 3 — 같은 key 조회 — 수량 갱신: 5](/assets/images/editorial/csharp-dictionary-deep-dive.svg)

*Dictionary 키 개념도 (설명용).*

## 4. 키 조회·갱신에서 발생하는 예외를 예방한다

Dictionary의 Add는 같은 key가 이미 있으면 ArgumentException을 발생시키고 인덱서는 없던 key를 읽을 때 KeyNotFoundException을 발생시킨다. TryGetValue는 존재 여부와 값을 한 번의 조회로 반환한다. 다음 예제는 대소문자가 다른 상품 코드를 같은 SKU로 처리하는 정책을 구현한다.

~~~csharp
using System;
using System.Collections.Generic;
var stock = new Dictionary<string,int>(StringComparer.OrdinalIgnoreCase);
stock.Add("SKU-A", 3);
if (!stock.TryGetValue("sku-a", out int count) || count != 3)
    throw new Exception("lookup failed");
stock["sku-a"] = count + 2;
if (stock.Count != 1 || stock["SKU-A"] != 5)
    throw new Exception("duplicate key");
if (stock.TryGetValue("SKU-B", out _))
    throw new Exception("unexpected item");
Console.WriteLine(stock["SKU-A"]); // 5
~~~

키 정책을 대소문자 무시로 선택하면 SKU-A와 sku-a를 같은 식별자로 취급한다. 식별자가 대소문자를 구분하는 업무에서는 Ordinal comparer를 사용한다. 문화권별 문자 비교가 필요한 이름 검색은 별도 정책을 설계한다.

## 5. 자료구조 선택과 비용

키 검색은 적절한 해시 분포를 가정하면 평균 O(1), ContainsValue는 일반적으로 O(n)이다. 키 타입의 Equals와 GetHashCode가 서로 일치해야 한다. key의 비교 기준을 바꾸는 mutable 객체는 저장 이후 조회를 깨뜨릴 수 있다. 출력 순서가 중요하다면 Dictionary 열거 순서에 기대지 말고 OrderBy 또는 SortedDictionary를 사용한다. 여러 스레드에서 쓰는 경우 일반 Dictionary는 동기화 없이 사용하지 않으며, ConcurrentDictionary의 복합 작업 계약도 확인한다. [Microsoft Dictionary 문서](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.dictionary-2)

<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
