---
layout: single
lang: en
locale: en-US
title: "Deep reinforcement learning: Q-networks, policy gradients and CartPole training"
excerpt: "Understand deep reinforcement learning and implement corrected Q-network examples using PyTorch and Gymnasium."
description: "Understand deep reinforcement learning and implement corrected Q-network examples using PyTorch and Gymnasium."
permalink: /en/ai/reinforcement-neural-network/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is deep reinforcement learning?

Deep reinforcement learning combines reinforcement learning and deep neural networks. An agent observes its environment, takes an action, receives reward and updates its policy to maximize expected cumulative reward. The abbreviation RNN normally means recurrent neural network, not reinforcement neural network; the standard name for the topic here is deep reinforcement learning (DRL).

![Deep reinforcement learning policy diagram](https://github.com/user-attachments/assets/58feb68d-1141-4548-a9af-e02a8e51ff72)

Image source: [Deep reinforcement learning scheme](https://www.researchgate.net/figure/Deep-reinforcement-learning-scheme-A-deep-neural-network-learns-the-policy_fig1_360910430).

## Methods, benefits and limitations

Deep networks can learn complex representations and policies end-to-end. Common approaches:

- Tabular Q-learning: learns state/action values without necessarily using a neural network.
- DQN: approximates Q-values with a network.
- Policy gradient: learns a parameterized policy directly.
- Actor-critic: combines a policy (actor) and value estimates (critic).

DRL is useful in games, simulated control and other sequential decision making, but may require substantial interaction, compute and tuning. Learning can be unstable; autonomy does not guarantee the learned policy is valid or desirable.

## Interaction and learning process

Observe state s, select action a, execute it, receive reward r and next state s', update the network, repeat. For Q-learning, the one-step target is r+γ max_a' Q_target(s',a') unless the episode truly terminates. Truncation due to a time limit is distinct from true termination.

## PyTorch demonstration

Install gymnasium and torch; run the example in a local Python environment. This simplified neural Q-learning loop uses exploration, targets for selected actions, a separate target network, and correct Gymnasium reset/step signatures.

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

Unlike the older version of this tutorial, the current transition's Q-value is trained against a target using the next state. The epsilon-greedy rule enables exploration. This is an educational online update, not complete DQN with replay memory, batched targets and extensive evaluation. Returns may vary and there is no guarantee of solving CartPole.

## Stable Baselines3 DQN example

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

The library implements a fuller DQN pipeline. Compare average return over independent evaluation seeds instead of a single successful episode. For rendering use an environment created with an appropriate render_mode.

## Practical evaluation

Design the environment, reward and termination rules carefully. Tune exploration, learning rate, discount factor, target-update rate and replay size on validation runs. Monitor instability, evaluate many seeds, and avoid overfitting to one simulator. Real-world control requires additional validation beyond a simulation score.

## References

- [Gymnasium CartPole](https://gymnasium.farama.org/environments/classic_control/cart_pole/)
- [Stable Baselines3 DQN](https://stable-baselines3.readthedocs.io/en/master/modules/dqn.html)
