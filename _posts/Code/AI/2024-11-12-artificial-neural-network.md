---
title:  "[AI] 인공신경망(Artificial Neural Network)의 기본 개념 정리 (Python 샘플코드 포함)"
excerpt: Artificial Neural Network

categories:
  - AI
tags:
  - [AI, 인공신경망, Artificial Neural Network, ANN]

toc: true
toc_sticky: true
 
date: 2024-11-12
last_modified_at: 2027-01-02
---

## 인공신경망(Artificial Neural Network)의 개념
---
머신러닝의 핵심적인 개념 중 하나인 인공신경망(Artificial Neural Network, ANN)은 인간의 뇌의 신경망 구조를 모방하여 만든 계산 모델입니다. <br> 마치 우리 뇌의 뉴런들이 서로 연결되어 정보를 처리하는 방식처럼, 인공신경망은 여러 개의 노드(node) 또는 *뉴런(neuron)* 들이 연결되어 네트워크를 형성하고, 이 네트워크를 통해 정보를 처리하고 학습합니다.

좀 더 구체적으로 설명하자면, 인공신경망은 입력층(input layer), 은닉층(hidden layer) (선택적), 그리고 *출력층(output layer)* 으로 구성됩니다. 입력층은 외부에서 데이터를 받아들이는 역할을 하고, 은닉층은 입력 데이터를 변환하고 추상화하는 역할을 하며, 출력층은 최종 결과를 출력하는 역할을 합니다. 각 노드는 이전 층의 노드들로부터 입력을 받아 가중치(weight)를 곱하고, 활성화 함수(activation function)를 거쳐 다음 층으로 출력을 전달합니다. <br>이러한 과정을 통해 네트워크는 입력 데이터에서 패턴을 학습하고, 예측이나 분류 등의 작업을 수행할 수 있게 됩니다.
<br>

![Image](https://github.com/user-attachments/assets/8a6b2685-7bd6-4ad1-932a-f57c9bb23222)
(출처 : https://www.geeksforgeeks.org/artificial-neural-networks-and-its-applications/)<br><br>


### 인공신경망(Artificial Neural Network)의 기본 구조
---
인공신경망은 크게 세 가지 층으로 구성됩니다.

* 입력층(Input Layer): 외부에서 데이터를 입력받는 층입니다. 입력 데이터의 각 특징(feature)에 해당하는 뉴런으로 구성됩니다. 예를 들어, 이미지 인식 문제에서 각 픽셀의 색상 값이 입력층의 뉴런에 해당될 수 있습니다.

* 은닉층(Hidden Layer): 입력층과 출력층 사이에 위치하며, 입력 데이터를 변환하고 추상화하는 역할을 합니다. 은닉층은 여러 개가 존재할 수 있으며, 각 은닉층은 이전 층의 출력을 입력으로 받아 처리합니다. 은닉층의 뉴런 개수는 문제의 복잡성에 따라 조절됩니다.

* 출력층(Output Layer): 최종 결과를 출력하는 층입니다. 문제의 종류에 따라 다양한 형태를 가질 수 있습니다. 예를 들어, 분류 문제에서는 각 클래스에 대한 확률 값을 출력하는 형태를 가질 수 있고, 회귀 문제에서는 연속적인 값을 출력하는 형태를 가질 수 있습니다.
<br><br>

#### 뉴런 (Neuron)
---
뉴런은 인공신경망의 기본 단위로, 입력 신호를 받아 처리하고 출력 신호를 생성하는 역할을 합니다. 각 뉴런은 다음과 같은 요소들로 구성됩니다.

* 입력 (Input): 이전 층의 뉴런으로부터 전달된 신호입니다.
* 가중치 (Weight): 각 입력 신호의 중요도를 나타내는 값입니다.
* 편향 (Bias): 뉴런의 활성화 여부를 조절하는 값입니다.
* 활성화 함수 (Activation Function): 뉴런의 출력을 결정하는 함수입니다. 입력 신호와 가중치를 곱하고 편향을 더한 값을 활성화 함수에 적용하여 출력 신호를 생성합니다.
<br><br>

#### 연결 (Connection)
---
뉴런과 뉴런 사이의 연결은 가중치를 통해 표현됩니다. 가중치는 입력 신호가 다음 뉴런에 얼마나 큰 영향을 미치는지 나타냅니다. 가중치가 클수록 해당 입력 신호는 다음 뉴런에 더 큰 영향을 미칩니다.
<br><br>

#### 활성화 함수 (Activation Function)
---
활성화 함수는 뉴런의 출력을 결정하는 중요한 역할을 합니다. 활성화 함수는 선형 변환된 입력 신호에 비선형성을 추가하여 신경망이 복잡한 패턴을 학습할 수 있도록 합니다. 대표적인 활성화 함수는 다음과 같습니다.

* 시그모이드 함수 (Sigmoid Function): 0과 1 사이의 값을 출력하는 함수로, 확률 값을 표현하는 데 사용됩니다.
* ReLU 함수 (Rectified Linear Unit Function): 입력값이 0보다 작으면 0을 출력하고, 0보다 크면 입력값을 그대로 출력하는 함수입니다.
* tanh 함수 (Hyperbolic Tangent Function): -1과 1 사이의 값을 출력하는 함수입니다.
<br><br>


### 인공신경망(Artificial Neural Network)의 종류
---
* 다층 퍼셉트론 (Multilayer Perceptron, MLP): 하나 이상의 은닉층을 가진 기본적인 형태의 신경망입니다.
* 합성곱 신경망 (Convolutional Neural Network, CNN): 이미지 처리에 특화된 신경망으로, 합성곱 연산을 사용하여 이미지의 특징을 추출합니다.
* 순환 신경망 (Recurrent Neural Network, RNN): 시퀀스 데이터 처리에 특화된 신경망으로, 이전 시점의 정보를 기억하는 메커니즘을 가지고 있습니다.
* 심층 신경망 (Deep Neural Network, DNN): 여러 개의 은닉층을 가진 신경망을 통칭하는 용어입니다.
<br><br>

### 인공신경망(Artificial Neural Network)의 활용 분야
---
* 이미지 인식: 사진 속 객체 인식, 얼굴 인식, 이미지 분류
* 자연어 처리: 텍스트 분류, 기계 번역, 챗봇, 감성 분석
* 음성 인식: 음성 명령 인식, 음성-텍스트 변환
* 추천 시스템: 사용자 맞춤형 상품 추천, 콘텐츠 추천
* 의료: 질병 진단, 의료 영상 분석, 신약 개발
* 금융: 주가 예측, 신용 평가, 사기 탐지
<br><br>

![X (4×2) → tanh hidden (4×8) → logits (4×1) → BCE → 역전파](/assets/images/editorial/ai-artificial-neural-network-deep-dive.svg)

## 역전파: 배열 차원과 손실 함수의 연결

배치 크기 N, 입력 2, 은닉 H, 출력 1이라면 X는 (N,2), W₁은 (2,H), b₁은 (1,H), y는 (N,1)입니다. y를 (N,)로 두면 (N,1) 출력과 브로드캐스팅되어 (N,N) 오차가 생길 수 있습니다. 이진 cross-entropy와 sigmoid 조합에서 출력 로짓에 대한 미분은 (p−y)/N입니다. 은닉층에 전달할 gradient는 가중치를 갱신하기 전에 계산해야 합니다. ReLU는 0 이하에서 gradient가 0이고, sigmoid는 극단 로짓에서 포화될 수 있습니다. 아래는 XOR을 학습하는 NumPy 구현으로 이전의 정의되지 않은 calculate_loss와 gradient shape 문제를 수정한 것입니다.

### XOR: 비선형 은닉층과 수치적으로 안정된 BCE

XOR은 단일 선형 경계로 완벽히 나눌 수 없습니다. 아래는 작은 교육 실험이며, 네 점에 모두 맞았다고 해서 새로운 데이터에 대한 일반화 성능을 입증하는 것은 아닙니다.


```python
import numpy as np
rng=np.random.default_rng(42)
X=np.array([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y=np.array([[0.],[1.],[1.],[0.]])
W1=rng.normal(size=(2,8)); b1=np.zeros((1,8))
W2=rng.normal(size=(8,1)); b2=np.zeros((1,1))
for step in range(8000):
    h=np.tanh(X@W1+b1)
    z=h@W2+b2
    p=1/(1+np.exp(-np.clip(z,-500,500)))
    loss=np.mean(np.logaddexp(0,z)-y*z)
    dz=(p-y)/len(X)
    dh=(dz@W2.T)*(1-h*h)
    g2=h.T@dz; g1=X.T@dh
    W2-=.1*g2; b2-=.1*dz.sum(axis=0,keepdims=True)
    W1-=.1*g1; b1-=.1*dh.sum(axis=0,keepdims=True)
pred=(p>=.5).astype(int)
print("loss",round(float(loss),5),"prediction",pred.ravel())
assert np.array_equal(pred,y)

```

출력 예측은 `[0 1 1 0]`입니다. 실제 프로젝트에서는 학습과 검증 loss를 분리해 과적합을 확인하고, 분류 threshold와 class imbalance를 별도로 조정합니다. 은닉층의 순전파와 gradient가 같은 시점의 가중치를 사용해야 합니다.

### 순전파에서 역전파까지 차원 확인

| 배열 | 차원 | 의미 |
|---|---|---|
| X | 4×2 | 두 특성의 4개 샘플 |
| W1 | 2×8 | 은닉층 가중치 |
| h | 4×8 | tanh 은닉 활성 |
| W2 | 8×1 | 출력 가중치 |
| z, p, y | 4×1 | 로짓, 확률, 정답 |

은닉층의 파라미터 수는 2×8+8=24, 출력층은 8×1+1=9로 총 33개입니다. 실행에서 BCE는 약 0.00217까지 감소했습니다. 작은 XOR 데이터에 대한 결과이지 성능 보장은 아닙니다. 학습률이 너무 크면 손실이 발산하거나 진동할 수 있고, 너무 작으면 학습이 지연됩니다. 데이터가 커지면 미니배치, 초기화, 정규화, validation 기반 early stopping 등을 비교합니다. 수치 gradient를 구할 수 있는 작은 네트워크에서 중앙차분으로 역전파 구현을 점검하면 shape 오류와 기울기 부호 오류를 찾는 데 도움이 됩니다.

[Top](#){: .btn .btn--primary }{: .align-right}
