---
title:  "[Algorithm] 아호 코라식 알고리즘(Aho Corasick Algorithm) 쉽게 배우기 (C++ 코드 예제 포함)"
excerpt: Aho Corasick Algorithm

categories:
  - Algorithm
tags:
  - [Algorithm, 아호 코라식 알고리즘, Aho Corasick Algorithm, Corasick]

toc: true
toc_sticky: true
 
date: 2025-02-12
last_modified_at: 2027-01-02
---

## 아호 코라식 알고리즘(Aho Corasick Algorithm) 이란?
---
아호-코라식(Aho-Corasick) 알고리즘은 **여러 개의 패턴을 한 번의 탐색으로 찾을 수 있는 문자열 검색 알고리즘** 입니다.
이 알고리즘은 **트라이(Trie)** + **실패 연결(Failure Link)** 을 사용하여 ***KMP 알고리즘을 확장한 방식*** 으로 동작합니다.

일반적인 문자열 검색 알고리즘(예: KMP)은 하나의 패턴만 찾을 수 있지만, 아호-코라식 알고리즘은 **여러 개의 패턴을 동시**에 찾을 수 있습니다.
따라서 스팸 필터링, DNA 서열 분석, 네트워크 패킷 분석과 같은 분야에서 널리 사용됩니다.

1. 트라이(Trie) 구성
   * 여러 개의 패턴을 저장하기 위해 **트라이 자료구조**를 사용합니다.
   * 패턴의 각 문자를 트리 노드로 저장합니다.
   * 패턴의 끝 부분에는 "출력(output)" 정보를 추가하여 매칭된 패턴을 추적할 수 있도록 합니다.

1. 실패 연결(Failure Link) 생성
   * KMP 알고리즘의 LPS(Longest Prefix Suffix) 배열과 유사한 개념입니다.
   * 한 노드에서 일치하는 문자가 없을 경우, 이동할 수 있는 **가장 긴 접두사(prefix) 위치**를 연결합니다.
   * 이를 통해 실패 발생 시, 즉시 다른 경로로 이동하여 검색 속도를 향상시킵니다.

2. 트라이를 사용한 문자열 검색
   * 텍스트를 처음부터 끝까지 탐색하면서, 트라이에서 일치하는 경로를 따라 이동합니다.
   * 만약 일치하는 경로가 없다면, 실패 연결(Failure Link)을 따라 이동하여 다시 검색을 시도합니다.
   * 패턴이 완전히 매칭될 경우, 출력(output) 정보를 이용하여 어떤 패턴이 검색되었는지 확인합니다.
<br><br>

![Image](https://github.com/user-attachments/assets/fd4a1f86-d895-4760-bd27-25acc6ce361b)<br>
(출처 : https://en.wikipedia.org/wiki/Aho%E2%80%93Corasick_algorithm)
<br><br>

### 아호 코라식 알고리즘 동작 과정

[예제]
```
패턴 목록: ["he", "she", "his", "hers"]
텍스트: "ahishers"
```

🔹 1. 트라이(Trie) 구성

- root → h → e → r → s (he, hers)
- root → h → i → s (his)
- root → s → h → e (she)

🔹 2. 실패 연결과 검색: she에서 실패 링크가 he로 이어지므로 두 패턴이 동시에 발견됩니다. 그의 상태에서 r, s가 이어지면 hers도 발견됩니다.

### 장단점
---
#### 장점
* 여러 개의 패턴을 한 번에 검색 가능
  * 일반적인 문자열 검색 알고리즘(예: KMP, Boyer-Moore)은 하나의 패턴만 검색하지만, 아호-코라식 알고리즘은 여러 개의 패턴을 동시에 검색할 수 있습니다.
  * 따라서 스팸 필터링, 악성 코드 탐지, 네트워크 보안 등에서 효율적으로 사용됩니다.

* 선형 시간 복잡도 (O(N + M + Z) (고정 알파벳과 효율적 출력 처리, Z는 매칭 수))
  * N: 텍스트 길이, M: 패턴 길이 총합
  * 검색 과정에서 한 번의 탐색으로 여러 패턴을 찾을 수 있어 매우 빠릅니다.
  * 일반적인 브루트포스(naive) 검색(O(N * M))보다 훨씬 효율적입니다.

* KMP의 LPS(Failure Function) 개념을 확장
  * 실패 연결(Failure Link)을 사용하여 일치하지 않는 경우에도 최대한 많이 이동합니다.
  * 따라서 불필요한 비교를 줄일 수 있어 검색 속도가 빠릅니다.

* 트라이(Trie) 구조를 활용한 검색 최적화
  * 트라이를 사용하여 빠른 탐색이 가능하며, 한 번 구축하면 여러 개의 문자열을 효율적으로 탐색할 수 있습니다.
  * 따라서 사전(dictionary) 기반 검색, 자동 완성 기능 등에 활용됩니다.

* 유니코드(Unicode) 및 다양한 문자 집합 지원 가능
  * 트라이의 키를 확장하면 한글, 일본어, 중국어 등 여러 문자 집합을 지원할 수 있습니다.
  * 따라서 다국어 텍스트 처리에도 적합합니다.

#### 단점
* 메모리 사용량이 큼 (O(M * Σ))
  * 트라이(Trie) 구조를 사용하기 때문에 메모리 사용량이 많을 수 있습니다.
  * 특히, 패턴이 많거나 문자의 종류(Σ, 알파벳 크기)가 클 경우 메모리 부담이 증가합니다.
  * 해결책: 트라이를 압축하여(Compact Trie, DAWG) 메모리 사용을 최적화할 수 있음.

* 구현이 복잡함
  * 단순한 문자열 검색 알고리즘(KMP, Rabin-Karp)보다 구현이 어렵습니다.
  * 트라이 구축, 실패 연결(Failure Link) 설정, 검색 과정 등이 필요하기 때문에 코드 길이가 길어질 수 있습니다.

* 트라이 구축에 시간이 걸림 (O(M))
  * 패턴이 많을수록 트라이를 구축하는 데 시간이 오래 걸릴 수 있습니다.
  * 하지만, 한 번 구축하면 여러 번 사용할 수 있어 검색은 빠르게 수행됩니다.

* 패턴이 많아지면 트라이 탐색 속도가 감소할 수 있음
  * 트라이에 저장된 패턴 수가 많아지면 탐색 과정에서 여러 번 이동해야 하는 경우가 발생할 수 있습니다.
  * 해결책: 트라이 최적화(압축 트라이, Double-Array Trie) 및 병렬 처리 기법 사용 가능.

* 단순한 검색에는 오버헤드가 있을 수 있음
  * 하나의 패턴만 검색하는 경우, KMP 또는 Boyer-Moore 알고리즘이 더 효율적일 수 있습니다.
  * 따라서, 패턴 개수가 적으면 굳이 아호-코라식을 사용할 필요가 없습니다.
<br>

### 사용 구분
---
#### 아호-코라식 알고리즘이 적합한 경우
✅ 여러 개의 패턴을 한 번에 검색해야 할 때<br>
✅ 사전(dictionary) 검색, 스팸 필터링, 악성 코드 탐지 등에 활용할 때<br>
✅ 텍스트가 길고 검색을 반복해야 할 때<br>
✅ 고정 알파벳에서 전처리와 탐색이 선형이며 실제 출력 비용을 포함하는 내 검색이 필요한 경우<br>

#### 아호-코라식보다 다른 알고리즘이 나은 경우
❌ 검색할 패턴이 1~2개뿐인 경우 → KMP, Boyer-Moore 사용 추천<br>
❌ 메모리 사용이 중요한 환경 (임베디드 시스템 등) → Rabin-Karp 사용 가능<br>
❌ 검색 대상이 작은 경우 → 단순한 브루트포스 검색으로 충분할 수도 있음<br>
<br>

### 시간 복잡도
---
* 트라이 구축: O(MΣ) (완전 전이표, Σ 고정이면 O(M)) (M: 패턴 문자열 길이 총합)
* 실패 연결(Failure Link) 구축: O(MΣ), 출력 복제 비용 별도
* 문자열 검색: O(N+Z) (N: 텍스트 길이, Z: 매칭 수)

➡ 최종 시간 복잡도: O(N + M + Z) (고정 알파벳과 효율적 출력 처리, Z는 매칭 수)
<br>

![root → s → sh → she → she → he (fail) → 출력: she, he → his / hers도 검출](/assets/images/editorial/algorithm-aho-corasick-deep-dive.svg)

## 실패 링크와 출력 링크를 정확히 이해하기

실패 링크는 현재까지 소비한 문자열의 가장 긴 진접미사 중 트라이에도 존재하는 접두사를 가리킵니다. 예를 들어 she의 실패 링크는 he이므로 she를 발견할 때 he도 출력해야 합니다. ahishers에서 his는 인덱스 1, she는 3, he와 hers는 4에서 시작합니다.

패턴 길이 합 M, 텍스트 길이 N, 알파벳 크기 Σ, 실제 매칭 수 Z라고 하면 완전 전이표 방식은 O(MΣ) 구축·공간, 출력 링크를 사용한 탐색은 O(N+Z)입니다. 모든 출력 목록을 실패 링크에서 복제하면 패턴의 접미사가 많이 겹칠 때 메모리가 늘어납니다. 아래 구현은 출력 링크 대신 실패 출력 복제를 사용해 이해를 돕되, 복제된 출력 ID의 총량을 별도로 고려해야 합니다. UTF-8을 바이트 단위로 처리하면 결과 인덱스 또한 바이트 위치입니다. 정규화 및 문자 단위 위치가 필요하면 입력/패턴을 동일하게 정규화해야 합니다.

### C++17: 인덱스 기반 노드 소유권, 겹치는 매치


```cpp
#include <array>
#include <cassert>
#include <iostream>
#include <queue>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
struct Node{
    array<int,26> next;
    vector<int> out;
    int fail=0;
    Node(){next.fill(-1);}
};
int index(char c){
    if(c<'a'||c>'z') throw invalid_argument("lowercase ASCII only");
    return c-'a';
}
int main(){
    vector<string> patterns={"he","she","his","hers"};
    vector<Node> trie(1);
    for(int id=0;id<int(patterns.size());++id){
        int u=0;
        for(char c:patterns[id]){
            int k=index(c);
            if(trie[u].next[k]<0){
                trie[u].next[k]=int(trie.size());
                trie.emplace_back();
            }
            u=trie[u].next[k];
        }
        trie[u].out.push_back(id);
    }
    queue<int> q;
    for(int k=0;k<26;++k){
        int v=trie[0].next[k];
        if(v<0) trie[0].next[k]=0;
        else q.push(v);
    }
    while(!q.empty()){
        int u=q.front();q.pop();
        for(int k=0;k<26;++k){
            int v=trie[u].next[k], f=trie[trie[u].fail].next[k];
            if(v<0) trie[u].next[k]=f;
            else{
                trie[v].fail=f;
                trie[v].out.insert(trie[v].out.end(),trie[f].out.begin(),trie[f].out.end());
                q.push(v);
            }
        }
    }
    string s="ahishers";
    int u=0, count=0;
    for(size_t i=0;i<s.size();++i){
        u=trie[u].next[index(s[i])];
        for(int id:trie[u].out){
            size_t start=i+1-patterns[id].size();
            assert(s.substr(start,patterns[id].size())==patterns[id]);
            cout<<patterns[id]<<":"<<start<<"\n";
            ++count;
        }
    }
    assert(count==4);
}
```

예상 출력은 his:1, she:3, he:4, hers:4입니다. 비어 있는 패턴의 의미는 별도로 정해야 하며 위 입력 계약은 소문자 ASCII의 비어 있지 않은 패턴입니다. 텍스트 청크가 나뉘면 상태 u를 다음 청크로 이어 줍니다.

### 로그 검색에서 패턴 수가 증가하는 경우

한 번 만든 전이 테이블을 반복적으로 사용할 수 있는 오류 코드 검색은 적절한 사용 사례입니다. 예를 들어 ERROR, ERR, TIMEOUT을 독립 패턴으로 정의하면 ERROR 문자열에서 ERR와 ERROR가 동시에 매칭됩니다. 실제 매칭 결과가 n개라면 결과 기록 자체에 O(n)이 필요합니다. 패턴이 수만 개라면 각 노드에 고정 알파벳 길이 배열을 둘 때 메모리를 예상해 보고, 희소 map과 출력 링크 구현의 구축 및 검색 비용을 비교합니다. 테이블을 완성한 뒤 패턴 삽입을 다시 수행하면 전이표와 원본 트라이가 섞이므로 재구축해야 합니다. 비어 있는 패턴을 허용하지 않는 입력 계약도 명시합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
