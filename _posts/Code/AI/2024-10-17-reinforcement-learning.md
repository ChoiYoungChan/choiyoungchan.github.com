---
title: "[AI] 강화학습(Reinforcement Learning)의 기본 개념 정리(Python 샘플코드 포함)"
excerpt: Reinforcement Learning

categories:
  - AI
tags:
  - [AI, 강화학습, Reinforcement Learning]

toc: true
toc_sticky: true
 
date: 2024-11-12
last_modified_at: 2027-01-02
---

## 강화학습(Reinforcement Learning)의 개념
---
강화 학습은 *에이전트(Agent)* 라는 주체가 *환경(Environment)* 과 상호작용하며 *보상(Reward)* 을 최대화하는 방향으로 학습하는 방식입니다. 마치 강아지 훈련과 비슷합니다. 강아지(에이전트)가 특정 행동(앉기)을 했을 때 간식(보상)을 주면, 강아지는 그 행동을 반복하게 됩니다. 반대로 잘못된 행동을 했을 때는 보상을 주지 않거나 벌을 주어 그 행동을 하지 않도록 학습시킵니다.

좀 더 학문적으로 표현하자면, 강화 학습은 에이전트가 환경의 상태(State)를 관찰하고, 주어진 상태에서 행동(Action)을 선택하며, 그 결과로 환경으로부터 보상(Reward)과 다음 상태(Next State)를 받는 과정을 통해 최적의 *정책(Policy)* 을 학습하는 것입니다. 정책은 주어진 상태에서 어떤 행동을 해야 보상을 최대화할 수 있는지에 대한 규칙 또는 전략입니다.
<br><br>


<img width="1120" alt="reinforcement-learning-figure" src="https://github.com/user-attachments/assets/1df53510-aea3-4632-bb0a-a25ce3d300fb" />
(출처 : https://www.ibm.com/think/topics/reinforcement-learning)<br><br>

### 강화 학습의 주요 구성 요소
---
* 에이전트 (Agent): 학습 주체. 환경과 상호작용하며 행동을 수행합니다.
* 환경 (Environment): 에이전트가 존재하는 세계. 에이전트에게 상태와 보상을 제공합니다.
* 상태 (State): 에이전트가 현재 처해 있는 상황. 에이전트는 환경을 관찰하여 현재 상태를 파악합니다.
* 행동 (Action): 에이전트가 환경에 대해 취할 수 있는 동작.
* 보상 (Reward): 에이전트의 행동에 대한 평가. 에이전트는 보상을 최대화하는 방향으로 학습합니다.
* 정책 (Policy): 주어진 상태에서 어떤 행동을 선택해야 하는지에 대한 규칙 또는 전략. 강화학습의 목표는 최적의 정책을 학습하는 것입니다.

<br><br>

### 강화 학습의 종류
---
강화 학습은 여러 가지 기준으로 분류할 수 있지만, 대표적인 분류는 다음과 같습니다.

* 모델 기반 (Model-Based) vs. 모델 프리 (Model-Free)
  * 모델 기반: 환경의 모델을 학습하여, 모델을 사용하여 미래의 상태와 보상을 예측합니다. 예측된 정보를 바탕으로 정책을 개선합니다.
  * 모델 프리: 환경의 모델을 학습하지 않고, 직접 환경과 상호작용하면서 얻은 경험을 통해 정책을 학습합니다.

* 가치 기반 (Value-Based) vs. 정책 기반 (Policy-Based)
  * 가치 기반: 각 상태 또는 상태-행동 쌍의 가치를 추정하여, 가치가 높은 행동을 선택하는 방식으로 학습합니다. Q-러닝, SARSA 등이 대표적인 알고리즘입니다.
  * 정책 기반: 정책을 직접 학습합니다. 정책을 나타내는 파라미터를 조정하여, 더 높은 보상을 얻을 수 있는 행동을 선택하도록 학습합니다. 정책 경사(Policy Gradient) 등이 대표적인 알고리즘입니다.

* On-Policy vs. Off-Policy
  * On-Policy: 현재 학습하고 있는 정책을 사용하여 행동을 선택하고 학습합니다. 즉, 경험을 생성하는 정책과 학습에 사용하는 정책이 동일합니다. SARSA가 대표적인 예입니다. 마치 자신이 운전하는 방식대로 운전 실력을 평가받는 것과 같습니다.
  * Off-Policy: 행동을 선택하는 정책과 학습에 사용하는 정책이 다릅니다. 다른 정책(예: 무작위 정책)으로 얻은 경험을 사용하여 현재 정책을 학습할 수 있습니다. Q-러닝이 대표적인 예입니다. 마치 다른 사람의 운전 경험을 보고 자신의 운전 실력을 향상시키는 것과 같습니다.
<br><br>

## 강화학습의 과정 및 Q-learning 실습

상태 s에서 행동 a를 선택해 보상 r과 다음 상태 s'를 관찰하고, Q(s,a)를 TD 타깃 r+γ max Q(s',a') 방향으로 업데이트한다. 단, 실제 종결 상태에서는 r만 사용한다. 보상 최대화는 보통 순간 보상이 아니라 할인 누적 보상을 대상으로 한다.

다음은 Gymnasium FrozenLake-v1 환경(미끄러짐 비활성화)에서 epsilon-greedy Q-learning을 학습한다. 설치: pip install gymnasium numpy. 탐험 중에 동률인 Q 값의 행동을 임의 선택한다.

~~~python
import gymnasium as gym
import numpy as np
rng=np.random.default_rng(42)
env=gym.make("FrozenLake-v1",is_slippery=False)
q=np.zeros((env.observation_space.n,env.action_space.n))
try:
    for ep in range(3000):
        state,_=env.reset(seed=42 if ep==0 else None)
        while True:
            if rng.random()<max(.05,1-ep/2000):
                action=int(rng.integers(env.action_space.n))
            else:
                action=int(rng.choice(np.flatnonzero(q[state]==q[state].max())))
            ns,r,terminated,truncated,_=env.step(action)
            target=r if terminated else r+.95*q[ns].max()
            q[state,action]+=.1*(target-q[state,action])
            state=ns
            if terminated or truncated:break
    success=0
    for ep in range(100):
        state,_=env.reset(seed=100+ep)
        while True:
            state,r,terminated,truncated,_=env.step(int(q[state].argmax()))
            success+=r
            if terminated or truncated:break
    print("evaluation success",success/100)
finally:
    env.close()
~~~

이 실험은 결정론적 4×4 지도에서의 결과다. 미끄러운 환경이나 더 큰 지도에서는 결과가 달라질 수 있다. 학습 성공률과 배포 성능을 구분하고 보상 정의와 실패 사례를 확인한다.

## 실무 검증: terminal과 truncation을 구분하기

목표 종료 상태에 도달하면 보상을 받았으므로 그 전이를 학습에서 제외하면 안 된다. 종결 상태에서는 미래 가치만 0으로 두고 보상 r을 이용해 Q를 갱신한다. 시간 제한에 따른 truncation과 환경 자체의 termination은 다르다. 아래는 외부 라이브러리 없이 한 단계의 Q 업데이트만 검증한다.

![Q-learning의 종결 처리](/assets/images/editorial/ai-reinforcement-learning-deep-dive.svg)

*s,a → r,s' → 종결: y=r → 계속: y=r+γ maxQ*

~~~python
def update(q,r,next_values,terminated,alpha=.1,gamma=.9):
    target=r if terminated else r+gamma*max(next_values)
    return q+alpha*(target-q)
assert abs(update(0,1,[10,20],True)-.1)<1e-12
assert abs(update(0,1,[10,20],False)-1.9)<1e-12
print("termination",update(0,1,[10,20],True))
print("continuation",update(0,1,[10,20],False))
~~~

위 FrozenLake 실험을 실제 실행한 결과 고정 seed의 100회 평가 성공률은 1.0이었다. 출력 0.1과 1.9다. 학습 과정에서 탐험 정책과 평가 정책을 나누고, 최종 정책을 별도 시드에서 평가한다. Gymnasium은 reset에서 (obs,info), step에서 (obs,reward,terminated,truncated,info)를 반환한다. episode 루프는 termination 또는 truncation에 종료하되 TD 타깃의 bootstrap은 termination만 보고 결정한다. [Gymnasium time limits](https://gymnasium.farama.org/tutorials/gymnasium_basics/handling_time_limits/).
