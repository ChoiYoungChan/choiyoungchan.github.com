---
layout: single
lang: ja
locale: ja-JP
title: "深層強化学習：Qネットワーク、Policy Gradient、CartPole学習"
excerpt: "深層強化学習とQネットワークを説明し、PyTorch・Gymnasiumで正しい学習例を実装します。"
description: "深層強化学習とQネットワークを説明し、PyTorch・Gymnasiumで正しい学習例を実装します。"
permalink: /ja/ai/reinforcement-neural-network/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 深層強化学習とは？

深層強化学習は強化学習と深層ニューラルネットワークを組み合わせます。エージェントは環境を観測し行動を選択し、報酬を得て期待累積報酬が大きくなるよう方策を更新します。RNNは通常Recurrent Neural Network（再帰型ニューラルネットワーク）の略語であり、この記事の主題はDeep Reinforcement Learning（DRL）です。

![深層強化学習による方策学習の図](https://github.com/user-attachments/assets/58feb68d-1141-4548-a9af-e02a8e51ff72)

画像出典：[Deep reinforcement learning scheme](https://www.researchgate.net/figure/Deep-reinforcement-learning-scheme-A-deep-neural-network-learns-the-policy_fig1_360910430)。

## 代表手法と長所・限界

深層ネットワークは複雑な表現と方策をend-to-endで学習できます。

- Q-learning：状態・行動価値を学習。表形式でも可能。
- DQN：ニューラルネットでQ値を近似。
- Policy Gradient：パラメータ化した方策を直接学習。
- Actor-Critic：方策（Actor）と価値推定（Critic）を使用。

ゲーム、シミュレーション制御、逐次意思決定に応用できますが、多数の相互作用、計算資源、調整が必要で学習が不安定になる場合があります。自律学習だけで妥当な方策が保証されるわけではありません。

## 相互作用と学習過程

状態sを観測し、行動aを選択・実行、報酬rと次状態s'を得て、ネットワークを更新します。Q-learningの一段階targetは真の終了でなければr+γ max_a' Q_target(s',a')です。時間制限によるtruncationと環境上のterminationは別です。

## PyTorchの実装

gymnasiumとtorchをインストールしてローカルPythonで実行します。探索、選択行動だけのtarget、別のtarget network、現在のGymnasium形式reset/stepを使います。

```python
import random
import numpy as np
import torch
from torch import nn
import gymnasium as gym

random.seed(42)
torch.manual_seed(42)
env = gym.make("CartPole-v1")
env.action_space.seed(42)
state_dim, action_dim = env.observation_space.shape[0], env.action_space.n
model = nn.Sequential(nn.Linear(state_dim,128),nn.ReLU(),
                      nn.Linear(128,128),nn.ReLU(),
                      nn.Linear(128,action_dim))
target = nn.Sequential(nn.Linear(state_dim,128),nn.ReLU(),
                       nn.Linear(128,128),nn.ReLU(),
                       nn.Linear(128,action_dim))
target.load_state_dict(model.state_dict())
opt = torch.optim.Adam(model.parameters(),lr=0.001)
gamma = 0.99
step = 0
for episode in range(300):
    state,_ = env.reset(seed=42 if episode==0 else None)
    terminated = truncated = False
    total = 0.0
    while not (terminated or truncated):
        x = torch.as_tensor(state,dtype=torch.float32).unsqueeze(0)
        q = model(x)
        epsilon = max(.05, .995**step)
        action = env.action_space.sample() if random.random()<epsilon else q.argmax(1).item()
        next_state,reward,terminated,truncated,_ = env.step(action)
        nx = torch.as_tensor(next_state,dtype=torch.float32).unsqueeze(0)
        with torch.no_grad():
            y = torch.tensor(float(reward)) + (0 if terminated else gamma*target(nx).max())
        loss = nn.functional.smooth_l1_loss(q[0,action],y)
        opt.zero_grad()
        loss.backward()
        opt.step()
        state = next_state
        total += reward
        step += 1
        if step % 100 == 0:
            target.load_state_dict(model.state_dict())
    if episode % 25 == 0:
        print(episode,total)
env.close()
```

旧例と異なり、現在の遷移のQ値を次状態に基づく目標に合わせて更新します。ε-greedyで探索します。教育用のオンライン更新であり、経験再生・バッチ学習・十分な評価を備えた完全なDQNではありません。報酬は変動し、CartPoleを必ず解けるわけではありません。

## Stable Baselines3でDQNを学習

```python
import gymnasium as gym
from stable_baselines3 import DQN

env = gym.make("CartPole-v1")
model = DQN("MlpPolicy",env,verbose=1,seed=42)
model.learn(total_timesteps=10_000)
for ep in range(5):
    obs,_ = env.reset(seed=1000+ep)
    finished = False
    total = 0
    while not finished:
        action,_ = model.predict(obs, deterministic=True)
        obs,reward,terminated,truncated,_ = env.step(int(action))
        total += reward
        finished = terminated or truncated
    print("Episode", ep, "return", total)
env.close()
```

ライブラリではより包括的なDQN学習が行われます。一回の成功ではなく複数独立評価seedで平均報酬を比較します。描画には適切なrender_modeを指定した環境を作成してください。

## 実践時の検証

環境、報酬、終了条件を適切に設計し、探索率、学習率、割引率、target更新間隔、replayサイズを検証実験で調整します。学習の不安定性を監視し、複数seedで評価します。一つのシミュレータに過学習しないよう注意しましょう。実制御への適用はシミュレーション以外の検証も必要です。

## 参考資料

- [Gymnasium CartPole](https://gymnasium.farama.org/environments/classic_control/cart_pole/)
- [Stable Baselines3 DQN](https://stable-baselines3.readthedocs.io/en/master/modules/dqn.html)
