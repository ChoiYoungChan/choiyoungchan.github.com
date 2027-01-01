---
title: "[AI] 심층 강화 학습(Deep Reinforcement Learning)과 DQN (Python 샘플코드 포함)"
excerpt: Deep Reinforcement Learning and DQN

categories:
  - AI
tags:
  - [AI, 강화 학습 신경망, Deep Reinforcement Learning, DQN]

toc: true
toc_sticky: true
 
date: 2024-11-12
last_modified_at: 2027-01-02
---

## 심층 강화 학습(Deep Reinforcement Learning)의 개념
---
심층 강화 학습(Deep Reinforcement Learning, DRL)은 **강화 학습(Reinforcement Learning)**과 **심층 신경망(Deep Neural Network)**을 결합한 형태입니다. 강화 학습은 **에이전트(Agent)**가 **환경(Environment)**과 상호작용하며 **보상(Reward)**을 최대화하는 방향으로 학습하는 방식입니다. 마치 **"당근과 채찍"**을 통해 동물을 훈련시키는 것과 유사합니다. <br>
DRL은 이러한 강화 학습 과정을 심층 신경망을 통해 더욱 효과적으로 수행합니다.
<br><br>

![Image](https://github.com/user-attachments/assets/58feb68d-1141-4548-a9af-e02a8e51ff72)<br>
(출처 : https://www.researchgate.net/figure/Deep-reinforcement-learning-scheme-A-deep-neural-network-learns-the-policy_fig1_360910430)<br><br>


### 심층 강화 학습(Deep Reinforcement Learning)의 특징
---
* End-to-End 학습: 입력부터 출력까지 전체 과정을 신경망을 통해 직접 학습합니다.
* 높은 표현력: 심층 신경망을 사용하여 복잡한 함수 관계를 표현할 수 있습니다.
* 다양한 알고리즘 적용: Q-Learning, Policy Gradient 등 다양한 강화 학습 알고리즘을 적용할 수 있습니다.
* 현실 세계 문제 해결: 게임, 로봇 제어, 자연어 처리 등 다양한 현실 세계 문제 해결에 적용 가능합니다.
<br><br>

### 심층 강화 학습(Deep Reinforcement Learning)의 종류
---
* Q-Learning: Q-value를 사용하여 최적의 행동을 학습하는 방법입니다.
* Deep Q-Network (DQN): Q-Learning에 심층 신경망을 적용한 방법입니다.
* Policy Gradient: 정책 함수를 직접 학습하여 최적의 행동을 선택하는 방법입니다.
* Actor-Critic: Actor와 Critic 두 개의 신경망을 사용하여 학습하는 방법입니다.
<br><br>

### 심층 강화 학습(Deep Reinforcement Learning)의 장단점
---
#### 장점
* 높은 성능: 복잡한 문제를 해결하는 데 뛰어난 성능을 보입니다.
* 자율 학습: 스스로 학습하므로, 사람이 직접 설계하기 어려운 전략을 학습할 수 있습니다.
* 다양한 분야 적용: 게임, 로봇 제어, 자연어 처리 등 다양한 분야에 적용 가능합니다.

#### 단점
* 학습 어려움: 학습이 불안정하거나 수렴하지 않을 수 있습니다.
* 많은 데이터 필요: 학습에 많은 데이터가 필요합니다.
* 계산 비용: 학습에 많은 계산 비용이 소요될 수 있습니다.
<br><br>

### 심층 강화 학습(Deep Reinforcement Learning)의 과정
---
1. 상태 관찰(Observation): 에이전트는 현재 환경 상태를 관찰합니다. 관찰 결과는 신경망의 입력으로 사용됩니다.
2. 행동 선택(Action Selection): 정책은 관찰 결과를 바탕으로 행동을 선택하며 탐색을 위해 무작위 행동도 사용합니다.
3. 행동 수행(Action Execution): 에이전트는 선택된 행동을 실제로 수행합니다.
4. 보상 획득(Reward Acquisition): 에이전트는 행동에 대한 보상 또는 벌칙을 받습니다.
5. 학습(Learning): 에이전트는 받은 보상을 바탕으로 신경망의 가중치를 업데이트하여 행동 전략을 개선합니다.
6. 반복(Iteration): 위 과정을 반복하며 학습을 진행합니다.
<br><br>


## Gymnasium 및 Stable Baselines3 예제 (설치 후 실행)

`pip install gymnasium stable-baselines3`로 실습 환경을 준비한다. 아래는 Gymnasium의 reset/step 반환 형식을 사용하고 학습과 평가 환경을 분리한다. 학습 횟수는 예제이며 실제 목표 성능은 여러 시드에서 평가한다.

~~~python
import gymnasium as gym
from stable_baselines3 import DQN
from stable_baselines3.common.evaluation import evaluate_policy
train = gym.make("CartPole-v1")
test = gym.make("CartPole-v1")
try:
    model = DQN("MlpPolicy", train, seed=42, verbose=0,
                buffer_size=10000, learning_starts=500)
    model.learn(total_timesteps=20000)
    mean, std = evaluate_policy(model, test, n_eval_episodes=10,
                                deterministic=True)
    print(f"reward={mean:.1f} ± {std:.1f}")
    obs, info = test.reset(seed=123)
    action, _ = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = test.step(int(action))
finally:
    train.close()
    test.close()
~~~

20,000 step 만으로 문제 해결을 보장하지 않는다. 학습 시 epsilon 감소, target update 간격, replay buffer와 seed를 기록한다. Gymnasium의 종료와 시간 제한을 분리해야 한다. 실제 학습 성능은 이 문서의 검증 환경에서 측정하지 않았다.

## 신경망을 이용한 강화 학습: TD 타깃의 수식과 검증

RNN은 통상 Recurrent Neural Network(순환 신경망)의 약어다. 신경망을 사용하는 강화 학습은 Deep Reinforcement Learning(DRL)이라고 부르는 것이 명확하다. DQN은 현재 s의 행동 a에 대한 Q(s,a)를 타깃 y = r + γ(1−terminated) max_a' Q_target(s',a')에 가깝게 학습한다. 이전 코드처럼 다음 상태의 Q 벡터를 현재 상태의 전체 Q 벡터에 맞추면 다른 행동의 값까지 부적절하게 바뀐다. 아래는 타깃만 계산하는 독립 예제다.

![DQN 학습의 올바른 TD 타깃](/assets/images/editorial/ai-reinforcement-neural-network-deep-dive.svg)

*s,a,r,s' → r + γ max Qtarget(s') → Qonline(s,a) 오차*

~~~python
import numpy as np
reward=np.array([1.,1.,-2.])
terminated=np.array([False,True,False])
next_q=np.array([[2.,4.],[7.,9.],[-1.,-3.]])
target=reward+.9*(~terminated)*next_q.max(axis=1)
assert np.allclose(target,[4.6,1.,-2.9])
print(target)
online=np.array([[3.,5.],[2.,0.],[-3.,2.]])
action=np.array([0,1,0])
chosen=online[np.arange(3),action]
loss=np.mean((chosen-target)**2)
print(round(loss,4))
~~~

출력 [4.6,1.0,-2.9]와 평균제곱 오차 1.19. terminated가 참인 실제 종결에서는 미래 보상을 제외한다. time-limit truncation은 환경 정의상 실제 종결이 아니므로 일반적으로 부트스트랩한다. DQN 구현은 경험 재생 버퍼, 별도 target network, epsilon-greedy 탐색, 독립 평가 환경이 중요하다. [DQN 논문](https://arxiv.org/abs/1312.5602), [Stable Baselines3 DQN](https://stable-baselines3.readthedocs.io/en/master/modules/dqn.html).
