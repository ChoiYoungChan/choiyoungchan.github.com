---
title:  "[Data Structure] 연결리스트(Linked List)"
excerpt: Linked List

categories:
  - Data Structure
tags:
  - [data structure, 연결리스트, Linked List, 링크드리스트]

toc: true
toc_sticky: true
 
date: 2023-09-23
last_modified_at: 2027-01-02
---

## 연결리스트(Linked List)란?
---
데이터를 노드(데이터, 포인터)로 구성하여 한줄로 쭉 연결시킨 선형 데이터 구조로 저장하는 자료구조 입니다. <br>
각 노드에는 데이터와 다음 노드를 가리키는 포인터(링크)로 이루어져 있으며, 이중연결리스트, 원형 연결리스트등 여러 종류가 있습니다. <br>
연결리스트를 응용해서 트리 또는 그래프 자료구조를 구현 하는것도 가능하며, 동적 메모리 할당이나 메모리 관리 등 사용하는 부분이 많으니 반드시 익혀야할 기본적인 자료구조입니다. <br>

물론 `List<T>`, `LinkedList<T>`는 C#에서 컬렉션으로 제공하고 있습니다.<br>
하지만, 직접 만들어 보는게 많은 도움이 되기 때문에 직접 구현하는 방식으로 예제 코드를 작성, 이후 C#에서 제공하는 `LinkedList<T>`를 사용하는 것을 보여 드리겠습니다. 
<br><br>

## 사용하는 이유(용도)
---
- 동적 메모리 할당. 연결 리스트는 노드별 동적 할당이 가능하지만 참조 및 할당 오버헤드가 발생합니다.
- 삽입과 삭제의 효율성. 중간에 데이터를 추가하거나 삭제할 때 배열과 달리 데이터를 이동시킬 필요가 없어 연결 리스트가 유용합니다.
- 메모리 관리. 배열은 크기가 고정되지만 연결 리스트는 동적으로 크기가 조절 가능합니다.
<br><br>

## 문제점&주의사항
---
- 검색 속도: 특정 위치에 직접 접근할 수 없어 검색 작업이 느립니다. 검색에는 순차 접근이 필요합니다
- 메모리 오버헤드: 각 노드는 포인터를 가지고 있어 메모리 사용량이 늘어날 수 있습니다.
- 연결 끊김 문제: 올바르게 노드를 연결하지 않으면 데이터가 손실될 수 있습니다.
<br><br>

![head ↔ 10 ↔ 20 ↔ 30 → Remove(20) → 10.Next = 30 → 30.Previous = 10](/assets/images/editorial/datastructure-linked-list-deep-dive.svg)

## 비용 비교: 탐색 후 삽입과 이미 가진 노드에 삽입은 다르다

연결 리스트는 노드 참조를 이미 알고 있다면 그 뒤에 O(1) 삽입 가능합니다. 인덱스나 값으로 위치를 찾는 데에는 O(n)이 필요합니다. 동적 배열 `List<T>`는 인덱스 O(1), 끝 삽입 amortized O(1), 중간 이동 O(n)입니다. 메모리 지역성과 노드별 참조 오버헤드 탓에 순회 성능은 배열이 더 나을 수 있습니다.

단일 연결 리스트에서 삭제할 때 이전 노드 또는 head를 수정해야 합니다. 이중 연결 리스트에서는 양쪽 링크와 head/tail을 모두 갱신합니다. 원형 리스트의 경우 null을 만나는 방식으로 순회하면 끝나지 않으므로 처음 노드로 돌아오면 멈춰야 합니다.

### C# 예제: 표준 `LinkedList<int>`의 노드 핸들 사용
기존 직접 구현의 컴파일 오류(AddAfter, AddLast, Remove)와 빈 리스트 역참조를 피하는 예시입니다. 직접 구현으로 공부할 경우 아래와 같은 불변식과 테스트 케이스를 먼저 작성합니다.


```csharp
using System;
using System.Collections.Generic;
class Program {
    static void Main() {
        var list = new LinkedList<int>();
        var a = list.AddLast(10);
        var b = list.AddLast(30);
        var c = list.AddAfter(a,20);
        if (c.Previous != a || c.Next != b) throw new Exception("links");
        list.Remove(c);
        list.RemoveFirst();
        list.RemoveLast();
        if (list.Count != 0 || list.First != null || list.Last != null)
            throw new Exception("empty list");
        Console.WriteLine("OK");
    }
}
```

예상 출력은 OK입니다. 같은 노드를 두 리스트에 동시에 삽입할 수 없으며 삭제된 노드를 재사용할 때는 소속 리스트를 먼저 확인해야 합니다. 빈 리스트에서 RemoveFirst/Last는 예외가 발생하므로 Count를 확인합니다. 예제는 API 기준 정적 검토했습니다.

### 직접 구현: 단일 연결 리스트

다음 클래스는 AddFirst, AddLast, 값 삭제를 구현하고 노드와 tail 참조를 외부에서 임의로 변경하지 못하게 합니다. 양 끝 삽입 O(1), 값 삭제 O(n)입니다. 중복 값은 처음 일치하는 하나만 삭제합니다. 빈 리스트, 처음/마지막 노드 삭제, 없는 값, 다시 삽입을 모두 검증할 수 있습니다.

```csharp
using System;
using System.Collections.Generic;

public sealed class IntList {
    sealed class Node {
        public readonly int Value;
        public Node Next;
        public Node(int value) { Value=value; }
    }
    Node head, tail;
    public void AddFirst(int value) {
        var n=new Node(value);
        n.Next=head;
        head=n;
        if(tail==null)tail=n;
    }
    public void AddLast(int value) {
        var n=new Node(value);
        if(tail==null)head=n;
        else tail.Next=n;
        tail=n;
    }
    public bool Remove(int value) {
        Node prev=null, current=head;
        while(current!=null && current.Value!=value) {
            prev=current;current=current.Next;
        }
        if(current==null)return false;
        if(prev==null)head=current.Next;
        else prev.Next=current.Next;
        if(tail==current)tail=prev;
        return true;
    }
    public IEnumerable<int> Values() {
        for(Node n=head;n!=null;n=n.Next)yield return n.Value;
    }
}
```

테스트: AddLast(10), AddFirst(5), AddLast(20)이면 [5,10,20]; Remove(5), Remove(20), Remove(10) 뒤에는 빈 배열; Remove(99)는 false; 이후 AddLast(7)로 [7]이 되어야 합니다. 순회 중 구조를 변경하는 동작은 이 구현의 계약에 포함하지 않습니다. C# 표준 컬렉션은 순회 중 변경에 대해 예외를 발생시키는 등 별도 동작을 정의합니다.

| 구조 | 헤드 삽입 | 위치 아는 삭제 | 인덱스 접근 |
|---|---|---|---|
| 동적 배열 | O(n) | O(n) | O(1) |
| 단일 연결 리스트 | O(1) | 이전 노드가 있으면 O(1) | O(n) |
| 이중 연결 리스트 | O(1) | 노드를 알면 O(1) | O(n) |

실제 데이터 수십만 건을 순회하는 경우 작업량과 할당을 함께 측정하고, 노드를 자주 옮기는 LRU 캐시 등에서는 Dictionary와 LinkedList를 조합할 수 있습니다. 노드 핸들로 O(1) 삭제 후 앞에 재삽입하는 원리입니다.

[Top](#){: .btn .btn--primary }{: .align-right}
