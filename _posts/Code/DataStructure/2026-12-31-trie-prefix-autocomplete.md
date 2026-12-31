---
title: "[Data Structure] Trie 자료구조로 접두사 검색과 자동 완성 구현하기"
excerpt: "Trie의 문자별 노드 구조와 단어 종료 표시, 접두사 검색 복잡도 및 사전 정렬 자동 완성을 Python으로 구현합니다."
categories:
  - Data Structure
tags:
  - Data Structure
  - Trie
  - Prefix Search
  - Autocomplete
  - Python
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2026-12-31
permalink: /data-structure/trie-prefix-autocomplete/
---

## 검색창에 앞부분을 입력하면 후보를 어떻게 찾을까?

검색어가 10만 개 있고 사용자가 입력할 때마다 prefix로 시작하는 단어를 찾아야 한다면 단순 배열 전체를 검사하는 방식은 반복 비용이 크다. Trie는 공통 접두사를 같은 노드 경로에서 공유하는 트리 자료구조다.

각 노드에는 다음 문자에 대응하는 자식 노드와 현재 경로가 실제 단어인지 표시하는 terminal 값이 있다. cat과 catalog를 함께 등록하면 cat 노드가 terminal이어면서 자식도 가질 수 있다.

## 1. 삽입·조회·접두사 확인 구현

```python
class Node:
    def __init__(self):
        self.children = {}
        self.terminal = False

class Trie:
    def __init__(self):
        self.root = Node()

    def insert(self, word: str):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = Node()
            node = node.children[ch]
        node.terminal = True

    def walk(self, prefix: str):
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def contains(self, word: str) -> bool:
        node = self.walk(word)
        return node is not None and node.terminal

    def complete(self, prefix: str, limit: int = 5):
        node = self.walk(prefix)
        if node is None or limit <= 0:
            return []
        results = []
        stack = [(node, prefix)]
        while stack and len(results) < limit:
            node, text = stack.pop()
            if node.terminal:
                results.append(text)
            for ch in sorted(node.children, reverse=True):
                stack.append((node.children[ch], text + ch))
        return results
```

```python
trie = Trie()
for word in ["car", "cat", "catalog", "dog"]:
    trie.insert(word)

assert trie.contains("cat")
assert not trie.contains("ca")
assert trie.complete("ca") == ["car", "cat", "catalog"]
assert trie.complete("cat", 1) == ["cat"]
assert trie.complete("z") == []
```

스택과 역순 자식 삽입을 이용해 사전 순서로 출력한다. 이 예에서 자식 키의 Python 문자열 비교 순서를 사용하므로 언어별 사전 정렬과 항상 일치하지는 않는다.

## 2. 복잡도

삽입과 정확한 검색은 단어 길이 L에 대해 평균 O(L)이다. prefix를 따라 내려가는 데는 평균 O(P)가 필요하고 후보를 꺼내는 작업은 방문 노드 수와 생성된 문자열 길이, 자식 정렬 비용에 따라 추가된다. Trie 구조는 공통 경로를 공유하지만 최악에는 저장된 총 문자 수에 비례한 공간을 요구한다. Python dict 기반 노드의 객체 오버헤드도 존재한다.

정적 사전이라면 정렬된 배열과 이분 탐색을 이용해 prefix 범위를 찾는 방법도 충분할 수 있다. 입력 데이터 크기와 갱신 빈도, 메모리 예산에 따라 선택한다.

## 3. 다국어와 실제 서비스

유니코드에서는 화면상 같은 글자가 서로 다른 코드 포인트 조합으로 표현될 수 있다. 정규화(NFC 등)를 적용할 필요가 있는지 결정하고 삽입과 조회에 같은 정책을 적용한다. 영어의 대소문자 무시 검색이라면 casefold를 검토하되 원본 표시 문자열을 별도로 유지한다.

실무 자동 완성은 사전 순서뿐 아니라 검색 빈도, 권한 및 문맥을 반영할 수 있다. prefix 후보의 랭킹을 계산하는 방식과 업데이트 비용을 별도로 설계한다.

## 참고 자료

- [Princeton Algorithms: Tries](https://algs4.cs.princeton.edu/52trie/)
- [Python unicodedata.normalize](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize)
