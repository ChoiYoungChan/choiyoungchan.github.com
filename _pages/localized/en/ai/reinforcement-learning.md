---
layout: single
lang: en
locale: en-US
title: "Reinforcement learning: agents, policies, rewards and tabular Q-learning"
excerpt: "Understand value and policy learning, on/off-policy methods, and correct terminal-state updates in FrozenLake with Gymnasium."
description: "Understand value and policy learning, on/off-policy methods, and correct terminal-state updates in FrozenLake with Gymnasium."
permalink: /en/ai/reinforcement-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is reinforcement learning?

An agent interacts with an environment and learns a policy to maximize expected cumulative reward. At each step it observes state s, selects action a, receives reward r and next state s'. Reward provides feedback on the objective; it is not necessarily the correct action label.

![Reinforcement learning agent/environment interaction](https://github.com/user-attachments/assets/1df53510-aea3-4632-bb0a-a25ce3d300fb)

Image source: [IBM reinforcement learning](https://www.ibm.com/think/topics/reinforcement-learning).

## Main components

Agent: decision maker. Environment: system producing consequences. State: relevant representation of current situation. Action: available choice. Reward: scalar feedback. Policy π(a|s): action-selection distribution. The return is often G_t=r_(t+1)+γr_(t+2)+…, where γ is a discount factor.

## Types

- Model-based learns or uses environment dynamics for planning. Model-free directly learns from experience.
- Value-based methods estimate state or action values, e.g. Q-learning and SARSA. Policy-based methods optimize a policy directly, e.g. policy gradients.
- On-policy learns the policy generating experience (SARSA). Off-policy can use another behavior policy (Q-learning), learning a greedy target from exploratory actions.

## Interaction and Q-learning

Initialize environment and Q-table before choosing actions. Use ε-greedy exploration to choose random actions sometimes, otherwise select a high estimated-value action. Observe next state, reward and termination; optionally store transition. Update:

```text
Q(s,a) ← Q(s,a)+α[r + γ max_a' Q(s',a') - Q(s,a)]
```

For a genuine terminal transition, drop the bootstrap term. Still update the reward from the terminal event. A time-limit truncation may require bootstrapping instead.

## Complete FrozenLake example

Install gymnasium. The deterministic FrozenLake simulation has 16 states and four movement actions; exploit random tie-breaking during training to avoid a persistent initial-action bias.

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

The output displays the table and success rate across 100 evaluation episodes without exploration. Since the map is deterministic, repeated episodes mainly confirm the learned path. Test multiple seeds and maps, and a slippery stochastic version for robust comparisons. Success depends on exploration and training length; there is no universal convergence guarantee for this finite training run.

## Applications and limitations

Games, simulated robotics, sequential recommendations, autonomous-system research and financial strategy research may use RL. Simulator performance does not guarantee real-world behavior or returns. Design rewards and termination carefully, evaluate independent episodes and consider the consequences of exploration before transferring a learned policy.

## Reference
- [Gymnasium FrozenLake](https://gymnasium.farama.org/environments/toy_text/frozen_lake/)
