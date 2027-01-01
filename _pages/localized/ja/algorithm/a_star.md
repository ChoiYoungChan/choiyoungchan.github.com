---
layout: single
lang: ja
locale: ja-JP
title: "C++のA*探索：許容的ヒューリスティックと経路復元"
excerpt: "既知コストと推定距離を組み合わせ、ポインタ不要の格子探索と最適性の条件を解説。"
description: "既知コストと推定距離を組み合わせ、ポインタ不要の格子探索と最適性の条件を解説。"
permalink: /ja/algorithm/a_star/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-11-05
last_modified_at: 2027-01-01 22:40:00 +0900
---

## A*が探索するノードの決め方

A*はf(n)=g(n)+h(n)を優先度として使います。gは始点からの既知の最小コスト、hは目標までの残りコストの推定値です。始点から広がるダイクストラ法に比べ、目標方向の有望な候補を優先します。

![A*による目標方向の探索](https://github.com/user-attachments/assets/079d6a2e-4153-4b50-a908-2748f6d8179c)

[元の図の出典](https://en.wikipedia.org/wiki/A*_search_algorithm)。

許容的ヒューリスティックは実際の残り最小コストを超えず、h(goal)=0です。一貫性まで満たす場合、すべての辺についてh(a) ≤ cost(a,b)+h(b)となります。適切な非負コストの条件下で最適探索を支え、一貫性があれば通常のクローズドリストを利用できます。一貫性がない場合は、より小さいコストが見つかったノードを再度開く必要が生じます。

| 移動モデル | ヒューリスティック候補 |
| --- | --- |
| 4方向・単位コスト | マンハッタン：abs(dx)+abs(dy) |
| ユークリッド距離に基づくコスト | ユークリッド：sqrt(dx²+dy²) |
| 8方向・単位コスト | チェビシェフ：max(abs(dx),abs(dy)) |

斜め移動が許されるとマンハッタン距離は過大評価になる場合があります。移動モデルに合う下界を選びます。h=0ならダイクストラ法と同様の探索になります。

## C++17格子探索例

始点(0,0)、目標(4,4)、4方向・単位コストとします。原文の生ポインタによる親ノード管理をインデックスに置き換え、古いキュー項目も除外しました。壁はgridのドットを#に変えて設定します。

```cpp
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <queue>
#include <tuple>
#include <vector>
using namespace std;
int main() {
    const int W=5,H=5, INF=numeric_limits<int>::max();
    vector<string> grid{".....",".....",".....",".....","....."};
    const int start=0, goal=W*H-1;
    auto h=[&](int id){return abs(id%W-goal%W)+abs(id/W-goal/W);};
    vector<int> dist(W*H,INF),parent(W*H,-1);
    using State=tuple<int,int,int>; // f, cost, node
    priority_queue<State,vector<State>,greater<State>> open;
    dist[start]=0; open.push({h(start),0,start});
    const int dx[]={0,0,1,-1},dy[]={1,-1,0,0};
    while(!open.empty()){
        auto [f,g,u]=open.top(); open.pop();
        if(g!=dist[u]) continue;
        if(u==goal) break;
        for(int i=0;i<4;++i){
            int x=u%W+dx[i], y=u/W+dy[i];
            if(x<0||y<0||x>=W||y>=H||grid[y][x]=='#') continue;
            int v=y*W+x;
            if(g+1<dist[v]){
                dist[v]=g+1; parent[v]=u;
                open.push({dist[v]+h(v),dist[v],v});
            }
        }
    }
    if(dist[goal]==INF){cout<<"No path\n";return 0;}
    vector<int> path;
    for(int u=goal;u!=-1;u=parent[u])path.push_back(u);
    reverse(path.begin(),path.end());
    cout<<"Cost: "<<dist[goal]<<"\n";
    for(int u:path)cout<<"("<<u%W<<","<<u/W<<") ";
    cout<<"\n";
}
```

全て通行可能なら期待コストは8で、同順位の処理によって経路自体は変わる場合があります。迂回路のあるケース、完全に遮断されたケースも試します。より安い経路を発見するたびにgと親を更新し、最後に親を逆にたどって経路を復元します。

座標を持つ一般の重み付きグラフでは、各辺のコストが物理的直線距離以上なら`std::hypot(x-xgoal,y-ygoal)`を候補にできます。それ以外は過大評価しないようスケーリングや別の推定を使います。探索量はグラフと推定精度に大きく依存します。
