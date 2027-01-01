---
layout: single
lang: ja
locale: ja-JP
title: "強化学習：エージェント・方策・報酬・表形式Q学習"
excerpt: "価値・方策学習、On/Off-policy、Gymnasium FrozenLakeの終了状態付きQ学習を解説します。"
description: "価値・方策学習、On/Off-policy、Gymnasium FrozenLakeの終了状態付きQ学習を解説します。"
permalink: /ja/ai/reinforcement-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 強化学習とは？

エージェントが環境と相互作用し、期待累積報酬が最大になる方策を学ぶ手法です。各段階で状態sを観測、行動aを選択し、報酬rと次状態s'を得ます。報酬は目的に対するフィードバックであり正解行動ラベルとは限りません。

![エージェントと環境の相互作用](https://github.com/user-attachments/assets/1df53510-aea3-4632-bb0a-a25ce3d300fb)

画像出典：[IBM reinforcement learning](https://www.ibm.com/think/topics/reinforcement-learning)。

## 構成要素

Agentは意思決定主体、Environmentは結果を返す環境、Stateは現在状況の表現、Actionは選択可能な行動、Rewardはスカラー評価、Policy π(a|s)は行動選択分布です。累積報酬は一般にG_t=r_(t+1)+γr_(t+2)+…と表されγは割引率です。

## 分類

- Model-basedは環境の動力学を学習・利用して計画し、Model-freeは経験から直接学習します。
- 価値ベースは状態・行動価値を推定（Q-learning、SARSA）。方策ベースは方策を直接最適化（Policy Gradient等）。
- On-policyは経験を生成する現在方策を学習（SARSA）。Off-policyは別の行動方策の経験を使えます（探索しながら貪欲なターゲットを学ぶQ-learning）。

## 相互作用とQ-learning

行動選択前に環境とQ表を初期化します。ε-greedyで一定確率のランダム探索と、それ以外の高価値行動を選択します。次状態、報酬、終了を取得し必要に応じて経験を保存して更新します。

```text
Q(s,a) ← Q(s,a)+α[r + γ max_a' Q(s',a') - Q(s,a)]
```

真の終了時にはbootstrap項を0にしますが、終端報酬も学習します。時間上限のtruncationではbootstrapを維持することが適切な場合があります。

## FrozenLakeの完全実装

gymnasiumをインストールします。決定論的なFrozenLakeは16状態、四つの移動行動を持ち、学習中は同点行動をランダムに選び初期の偏りを防ぎます。

```python
import gymnasium as gym
import numpy as np
rng=np.random.default_rng(42)
env=gym.make("FrozenLake-v1",is_slippery=False)
env.action_space.seed(42)
Q=np.zeros((env.observation_space.n,env.action_space.n))
alpha,gamma=.1,.99
for episode in range(3000):
    state,_=env.reset(seed=42 if episode==0 else None)
    terminated=truncated=False
    epsilon=max(.1,.995**episode)
    while not (terminated or truncated):
        if rng.random()<epsilon:
            action=env.action_space.sample()
        else:
            action=int(rng.choice(np.flatnonzero(Q[state]==Q[state].max())))
        next_state,reward,terminated,truncated,_=env.step(action)
        target=reward+(0 if terminated else gamma*Q[next_state].max())
        Q[state,action]+=alpha*(target-Q[state,action])
        state=next_state

successes=0
for i in range(100):
    state,_=env.reset(seed=1000+i)
    finished=False
    while not finished:
        action=int(Q[state].argmax())
        state,reward,terminated,truncated,_=env.step(action)
        finished=terminated or truncated
        if terminated and reward>0:
            successes+=1
print(Q)
print("Success rate",successes/100)
env.close()
```

探索を停止した100回の評価エピソードで成功率とQ表を表示します。決定論的な地図では主に学習経路の確認となるため、複数seedや地図、滑る確率的環境で堅牢性を調べます。探索と学習量で成功率は変わり有限回の学習で収束が保証されるわけではありません。

## 応用と限界

ゲーム、ロボットシミュレーション、逐次推薦、自律システム研究、金融戦略研究に利用されます。シミュレーション成績は実世界の成功や利益を保証しません。報酬・終了条件を設計し、独立エピソードで評価し、実環境への方策移行前に探索による影響も検討します。

## 参考資料
- [Gymnasium FrozenLake](https://gymnasium.farama.org/environments/toy_text/frozen_lake/)
