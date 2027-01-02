---
title: "[AI] 은닉 마르코프 모델(Hidden Markov Model)의 기본 개념 정리 (Python 샘플코드 포함)"
excerpt: Hidden Markov Model

categories:
  - AI
tags:
  - [AI, 은닉 마르코프 모델, Hidden Markov Model]

toc: true
toc_sticky: true
 
date: 2024-11-12
last_modified_at: 2027-01-02
---

## 은닉 마르코프 모델(Hidden Markov Model)의 개념
---
은닉 마르코프 모델(HMM)은 시간에 따라 변하는 시스템을 모델링하는 확률적 모델입니다. 특히, 시스템의 상태가 직접적으로 관측되지 않고, 그 상태에 따라 발생하는 관측값(observation)을 통해서만 간접적으로 추론할 수 있을 때 유용합니다. "은닉(Hidden)"이라는 이름은 바로 이러한 숨겨진 상태를 의미합니다.

간단한 예를 들어보겠습니다. 매일 아이스크림을 얼마나 먹었는지 기록한다고 가정해 봅시다. 아이스크림 소비량은 직접 기록하기 때문에 관측 가능합니다. 반면에, 그날의 날씨는 기록하지 않았기 때문에 직접적으로 알 수 없습니다. 하지만, 날씨가 더우면 아이스크림을 더 많이 먹을 가능성이 높고, 날씨가 추우면 아이스크림을 덜 먹을 가능성이 높다는 것을 알고 있습니다. 이때, 날씨는 은닉 상태가 되고, 아이스크림 소비량은 관측값이 됩니다. HMM은 이러한 관계를 모델링하여 관측된 아이스크림 소비량을 통해 숨겨진 날씨 상태를 추론하는 데 사용될 수 있습니다. 마치 탐정이 여러 단서(관측값)를 통해 사건의 진실(은닉 상태)을 추론하는 것과 같습니다.
<br><br>

![Image](https://github.com/user-attachments/assets/c948be52-229f-4b95-bd4b-be80d686dd2f)
(출처 : https://en.wikipedia.org/wiki/Hidden_Markov_model)<br><br>

### 마르코프 가정 (Markov Assumption)
---
HMM은 마르코프 가정이라는 중요한 가정을 기반으로 합니다. 마르코프 가정은 현재 상태는 바로 이전 상태에만 의존한다는 가정입니다. 즉, 과거의 모든 상태가 현재 상태에 영향을 미치는 것이 아니라, 바로 직전 상태만이 현재 상태에 영향을 미친다고 가정합니다. 예를 들어, 오늘의 날씨는 어제의 날씨에만 영향을 받고, 그 이전의 날씨에는 직접적인 영향을 받지 않는다고 가정하는 것입니다. 마치 도미노가 바로 앞의 도미노에 의해서만 넘어지는 것과 같습니다.
<br><br>

### HMM의 구성 요소
---
HMM은 다음과 같은 요소들로 구성됩니다.

* 상태 (States): 시스템이 가질 수 있는 유한한 개수의 상태. 위 예시에서는 "더움", "추움"과 같은 날씨 상태가 됩니다.
* 관측값 (Observations): 각 상태에서 발생할 수 있는 관측 가능한 값. 위 예시에서는 아이스크림 소비량이 됩니다.
* 상태 전이 확률 (State Transition Probabilities): 한 상태에서 다른 상태로 전이할 확률. 예를 들어, "더움"에서 "추움"으로 날씨가 바뀔 확률입니다.
* 방출 확률 (Emission Probabilities): 각 상태에서 특정 관측값이 발생할 확률. 예를 들어, "더움" 상태에서 아이스크림을 많이 먹을 확률입니다.
* 초기 상태 확률 (Initial State Probabilities): 시스템이 처음 시작할 때 각 상태에 있을 확률. 예를 들어, 첫날 날씨가 "더움"일 확률입니다.
<br><br>

### 은닉 마르코프 모델(Hidden Markov Model)의 활용 분야
---
HMM은 시간적인 맥락을 가지는 데이터를 분석하는 데 매우 유용하며, 다양한 분야에서 활용됩니다.

* 음성 인식: 음성 신호를 분석하여 단어나 문장을 인식합니다. 음성 신호의 변화 패턴을 HMM으로 모델링하여, 발화된 단어를 인식할 수 있습니다.
* 자연어 처리: 텍스트의 품사 태깅, 개체명 인식 등에 사용됩니다. 단어 시퀀스를 관측값으로, 품사 시퀀스를 은닉 상태로 간주하여 문맥에 맞는 품사를 추론할 수 있습니다.
* 생물 정보학: DNA 서열 분석, 단백질 구조 예측 등에 활용됩니다. DNA 염기 서열을 관측값으로, 유전자 또는 단백질의 상태를 은닉 상태로 모델링할 수 있습니다.
* 금융: 주가 예측, 시장 변동성 분석 등에 사용됩니다. 주가 변동을 관측값으로, 시장의 상태를 은닉 상태로 모델링하여 미래의 주가 변동을 예측할 수 있습니다.
* 행동 인식: 비디오에서 사람의 행동을 인식합니다. 비디오 프레임의 변화를 관측값으로, 사람의 행동 패턴을 은닉 상태로 모델링할 수 있습니다.
* 기타: 날씨 예측, 로봇 공학, 제조 공정 모니터링 등 다양한 분야에서 활용됩니다.
<br><br>

![π × B(o₀) → 전이 A → 방출 B(o₁) → sum: Forward / max: Viterbi](/assets/images/editorial/ai-hidden-markov-model-deep-dive.svg)

## Forward, Viterbi, 학습의 차이를 실제 확률로 검증

αₜ(j)=Bⱼ(oₜ)Σᵢ αₜ₋₁(i)Aᵢⱼ로 관측 시퀀스의 모든 은닉 경로 확률을 합칩니다. Viterbi는 합 대신 max와 backpointer를 사용해 단 하나의 가장 가능성 높은 전체 경로를 찾습니다. 두 알고리즘의 결과는 같지 않습니다. Forward-Backward는 각 시점의 상태 사후 분포, Baum-Welch는 기대 전이 및 방출 횟수를 이용해 파라미터를 갱신합니다. 길이 T, 상태 K라면 O(TK²); 장기 데이터는 log-space 또는 scaling으로 처리합니다.

원래 예제의 정수 관측값은 최신 hmmlearn의 MultinomialHMM(카테고리별 횟수 벡터) 대신 CategoricalHMM에 해당합니다. score_samples는 로그 가능도 하나와 시점별 사후 확률 배열을 반환합니다. 여러 시퀀스는 lengths로 경계를 지정하고 시퀀스별 값은 각각 score를 호출합니다. 초기 파라미터를 보존해 평가할 때 fit을 호출하지 않거나 init_params=""를 명시합니다. [공식 API](https://hmmlearn.readthedocs.io/en/latest/api.html)

### 라이브러리 없이 3일 관측의 모든 경로와 비교


```python
import itertools
import numpy as np
pi=np.array([.6,.4])
A=np.array([[.7,.3],[.4,.6]])
B=np.array([[.1,.4,.5],[.6,.3,.1]])
obs=[0,1,2]
alpha=pi*B[:,obs[0]]
v=alpha.copy(); back=[]
for o in obs[1:]:
    alpha=(alpha@A)*B[:,o]
    candidate=v[:,None]*A
    back.append(candidate.argmax(axis=0))
    v=candidate.max(axis=0)*B[:,o]
state=int(v.argmax()); path=[state]
for b in reversed(back):
    state=int(b[state]);path.append(state)
path=path[::-1]
def prob(z):
    p=pi[z[0]]*B[z[0],obs[0]]
    for t in range(1,len(z)):
        p*=A[z[t-1],z[t]]*B[z[t],obs[t]]
    return p
paths=list(itertools.product(range(2),repeat=len(obs)))
assert np.isclose(alpha.sum(),sum(map(prob,paths)))
assert tuple(path)==max(paths,key=prob)
print("P(obs)",alpha.sum(),"best path",path,"P(path,obs)",v.max())

```

위 검증은 2³=8개 경로를 전수 비교합니다. 학습에서는 독립 시퀀스를 잇지 않도록 길이를 제공하고, EM 초기화에 따라 국소 최적해에 머물 수 있으므로 여러 seed별 검증 가능도를 비교합니다.

### 수치 검산과 실무 응용

실행 결과 P(obs)=0.033612, 최선 경로는 [1,0,0], 그 경로와 관측의 결합확률은 0.01344입니다. 나머지 경로의 확률까지 더하면 관측 확률이 되므로 둘을 구분합니다. 사후 경로 확률은 0.01344 / 0.033612입니다.

실제 공정 데이터에서 정상/이상 상태를 은닉 상태로 두고 진동 수준을 관측하는 경우, 상태 전이의 지속성을 반영할 수 있습니다. 다만 센서 값이 연속이면 CategoricalHMM 대신 GaussianHMM 같은 방출 모델을 고려합니다. 공정 조건 변경에 따라 전이/방출 확률이 바뀌면 동일한 파라미터로 설명하기 어려우므로 시간 구간별 검증과 재학습 기준이 필요합니다. 미래 측정치를 사용하는 smoothing과 현재까지의 데이터만 쓰는 filtering도 운영 시점에 따라 구별합니다.

### Baum-Welch 1회: 독립된 관측 시퀀스에서 학습

다음은 짧은 시퀀스에서 직접 구현한 EM의 한 단계입니다. 기대 시작 상태 횟수, 전이 횟수, 방출 횟수를 모아 M-step에서 각각 정규화합니다. 짧은 교육용 데이터에만 일반 확률 공간을 사용하고, 길이가 큰 시퀀스에서는 스케일링이나 로그 공간이 필요합니다. 학습 가능도가 증가해도 검증 가능도의 증가를 보장하지는 않습니다.

```python
import numpy as np
pi=np.array([.6,.4]); A=np.array([[.7,.3],[.4,.6]])
B=np.array([[.1,.4,.5],[.6,.3,.1]])
seqs=[[0,1,2,2,1],[2,2,1,0,0],[0,0,1,2,2],[1,2,1,0,1]]
def fb(o):
    a=np.zeros((len(o),2));b=np.ones_like(a)
    a[0]=pi*B[:,o[0]]
    for t in range(1,len(o)):a[t]=(a[t-1]@A)*B[:,o[t]]
    for t in range(len(o)-2,-1,-1):b[t]=A@(B[:,o[t+1]]*b[t+1])
    p=a[-1].sum()
    gamma=a*b/p
    xi=np.array([a[t,:,None]*A*(B[:,o[t+1]]*b[t+1])[None,:]/p
                 for t in range(len(o)-1)])
    return np.log(p),gamma,xi
before=sum(fb(o)[0] for o in seqs)
pcount=np.zeros(2);acount=np.zeros((2,2));bcount=np.zeros((2,3))
for o in seqs:
    _,g,x=fb(o);pcount+=g[0];acount+=x.sum(axis=0)
    for t,v in enumerate(o):bcount[:,v]+=g[t]
pi=pcount/pcount.sum()
A=acount/acount.sum(axis=1,keepdims=True)
B=bcount/bcount.sum(axis=1,keepdims=True)
after=sum(fb(o)[0] for o in seqs)
assert after>=before-1e-10
print(round(before,4),round(after,4))
```

[Top](#){: .btn .btn--primary }{: .align-right}
