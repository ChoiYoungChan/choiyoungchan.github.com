---
title:  "[Algorithm] 백 트래킹(Backtracking)쉽게 배우기 (C++ 코드 예제 포함)"
excerpt: 백 트래킹(Backtracking)

categories:
  - Algorithm
tags:
  - [Algorithm, 알고리즘, 백 트래킹, Backtracking]

toc: true
toc_sticky: true
 
date: 2023-09-05
last_modified_at: 2027-01-02
---

## 백트래킹은 불가능한 후보의 하위 탐색을 생략합니다

부분 해를 하나씩 확장하다가 현재 조건을 위반하면 그 경로의 자손도 유효 해가 될 수 없다는 사실을 이용합니다. 탐색 순서는 흔히 DFS를 사용하지만 핵심은 안전한 가지치기입니다. 잘못된 가지치기는 정답을 버릴 수 있으므로 해의 존재·최적성을 자동 보증하는 방식이 아닙니다.

![N-Queens 탐색 트리에서 충돌 후보를 가지치는 구조](/assets/images/editorial/backtracking-queens.svg)

## N-Queens: 행마다 한 퀸만 배치

N×N 체스판에서 퀸들이 같은 열, 같은 대각선에 있지 않게 배치합니다. row와 col에 대한 두 대각선의 식별자는 row-col+N-1과 row+col입니다. 행별로 퀸을 하나씩 배치하면 같은 행 충돌은 자연스럽게 제거됩니다.

~~~cpp
#include <cassert>
#include <functional>
#include <vector>

long long count_queens(int n) {
    if (n<0 || n>14) return 0; // 이 예제의 실습 범위
    std::vector<bool> cols(n),diag1(2*n+1),diag2(2*n+1);
    long long answers=0;
    std::function<void(int)> dfs = [&](int row) {
        if(row==n) { ++answers; return; }
        for(int col=0;col<n;++col) {
            int a=row-col+n-1, b=row+col;
            if(cols[col] || diag1[a] || diag2[b]) continue;
            cols[col]=diag1[a]=diag2[b]=true;
            dfs(row+1);
            cols[col]=diag1[a]=diag2[b]=false;
        }
    };
    dfs(0);
    return answers;
}

int main() {
    assert(count_queens(1)==1);
    assert(count_queens(2)==0);
    assert(count_queens(4)==2);
    assert(count_queens(8)==92);
}
~~~

C++17 빌드에서 각 테스트가 통과합니다. n이 4일 때 해 2개, n이 8일 때 92개를 세며 모든 체스판을 화면에 출력하지 않아 탐색 수와 출력 비용을 분리합니다.

## 왜 되돌리는 단계가 필요한가

한 후보의 열·대각선 사용 여부를 표시하고 재귀 호출을 수행했으면 원상 복구해야 다음 후보가 이전에 선택되지 않았던 것처럼 탐색됩니다. 표시를 되돌리지 않으면 실제 가능한 배치가 잘못 차단됩니다. 충돌 확인을 매 행 O(n) 검사 대신 배열 조회로 수행합니다.

최악의 탐색 규모는 여전히 지수 또는 팩토리얼 형태로 커질 수 있습니다. 가지치기의 실제 개선 효과는 방문 노드를 계수하여 비교합니다. 최적화 문제라면 현재 후보가 단순히 유효한가뿐 아니라 얻을 수 있는 최대 이익의 상한이 현재 최적해보다 나은지도 검토할 수 있습니다. 단, 그 상한의 타당성이 증명되어야 합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
