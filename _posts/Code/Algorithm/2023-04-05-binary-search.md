---
title:  "[Algorithm] 이진 탐색(Binary Search)쉽게 배우기 (C++ 코드 예제 포함)"
excerpt: 이진 탐색(Binary Search)

categories:
  - Algorithm
tags:
  - [Algorithm, 알고리즘, 이진 탐색, Binary Search]

toc: true
toc_sticky: true
 
date: 2023-04-05
last_modified_at: 2027-01-02
---

## 정렬된 범위에서 값의 경계를 찾기

이진 탐색은 정렬된 배열 또는 단조 조건에서 후보 범위를 절반씩 줄이는 방식입니다. 무작위 접근 가능한 배열에서는 비교 횟수가 O(log n)입니다. 연결 리스트는 중간 원소로 이동하는 데 시간이 걸릴 수 있고, 매 탐색 전에 정렬해야 하는 경우 정렬 비용도 함께 고려합니다.

![정렬 배열의 반열린 범위 [lo,hi)와 mid 갱신](/assets/images/editorial/binary-search-bound.svg)

## 1. lower_bound를 직접 구현하기

lower_bound는 target 이상인 첫 위치를 반환합니다. 반열린 구간 [lo,hi)로 찾으면 빈 배열 및 크기 뒤 경계도 자연스럽게 처리됩니다.

~~~cpp
#include <algorithm>
#include <cassert>
#include <cstddef>
#include <vector>

std::size_t lower_index(const std::vector<int>& a,int target) {
    std::size_t lo=0,hi=a.size();
    while(lo<hi) {
        std::size_t mid=lo+(hi-lo)/2;
        if(a[mid]<target) lo=mid+1;
        else hi=mid;
    }
    return lo;
}

int main() {
    std::vector<int> a{2,5,8,8,8,16,23};
    assert(lower_index(a,8)==2);
    assert(lower_index(a,9)==5);
    assert(lower_index(a,99)==a.size());
    assert(lower_index({},3)==0);
    auto lower=std::lower_bound(a.begin(),a.end(),8);
    auto upper=std::upper_bound(a.begin(),a.end(),8);
    assert(upper-lower==3);
    assert(std::binary_search(a.begin(),a.end(),8));
    assert(!std::binary_search(a.begin(),a.end(),42));
}
~~~

lower_index에서 a.size()는 찾을 값 이상인 요소가 없다는 뜻입니다. std::lower_bound가 end()를 반환할 수 있으므로 역참조 전에 비교합니다. std::upper_bound는 target보다 큰 첫 위치입니다. 둘을 함께 이용하면 중복된 값의 개수를 계산할 수 있습니다.

## 2. 탐색의 불변식

매 반복에서 인덱스 lo보다 앞은 target 미만이고, hi부터는 target 이상이라는 계약을 유지합니다. mid는 [lo,hi) 내부에 있고, 어느 분기에서도 구간이 줄어듭니다. lo+(hi-lo)/2는 lo+hi의 산술 오버플로 가능성을 줄이는 관용구입니다.

## 3. 검증 예시

~~~cpp
#include <algorithm>
#include <cassert>
#include <random>
#include <vector>
// 위 lower_index 함수와 함께 실행
void randomized_test() {
    std::mt19937 rng(42);
    for(int t=0;t<300;++t) {
        std::vector<int> a(rng()%40);
        for(auto& x:a) x=int(rng()%30)-15;
        std::sort(a.begin(),a.end());
        int target=int(rng()%40)-20;
        auto ref=std::lower_bound(a.begin(),a.end(),target);
        assert(lower_index(a,target)==
            static_cast<std::size_t>(ref-a.begin()));
    }
}
~~~

상한보다 큰 값, 최소값보다 작은 값, 빈 배열, 중복 값, 음수 값을 검증합니다. 입력 정렬 계약을 충족하지 않으면 알고리즘이 정상 결과를 보장하지 않습니다. 또한 여러 값이 같은 비교기 기준을 만족해야 하므로 사용자 정의 비교 함수도 일관되게 사용합니다.

실제 상품 SKU나 타임스탬프 목록의 구간을 찾을 때 lower_bound/upper_bound를 활용할 수 있습니다. 단일 존재 여부만 확인하려면 std::binary_search가 간단합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
