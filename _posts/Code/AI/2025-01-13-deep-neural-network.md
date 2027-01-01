---
title:  "[AI] 심층 신경망(Deep Neural Network)의 기본 개념 정리 (Python 샘플코드 포함)"
excerpt: Deep Neural Network

categories:
  - AI
tags:
  - [AI, 인공신경망, Deep Neural Network, DNN]

toc: true
toc_sticky: true
 
date: 2025-01-13
last_modified_at: 2027-01-02
---

## 심층 신경망(Deep Neural Network)의 개념
---
심층 신경망(Deep Neural Network, DNN)은 **인공 신경망(Artificial Neural Network)**의 한 종류로, **여러 개의 은닉층(Hidden Layer)**을 가진 신경망을 의미합니다. 마치 **"뇌의 구조"**를 모방한 DNN은 복잡한 패턴을 학습하고 높은 수준의 추론 능력을 보여줍니다. 이미지 인식, 자연어 처리, 음성 인식 등 다양한 분야에서 핵심적인 역할을 수행합니다.
<br><br>

![Image](https://github.com/user-attachments/assets/9f4845ec-2fcb-4608-a898-9b4885e7d261)<br>
(출처 : https://www.researchgate.net/figure/Deep-Neural-Network-DNN-example_fig2_341037496)<br><br>


### 심층 신경망(Deep Neural Network)의 특징
---
높은 표현력(High Representation Power): 여러 개의 은닉층을 통해 복잡한 비선형 관계를 학습하고 표현할 수 있습니다.
Feature Extraction: 입력 데이터에서 유용한 특징을 자동으로 추출하여 학습에 활용합니다.
End-to-End 학습: 입력부터 출력까지 전체 과정을 신경망을 통해 직접 학습합니다.
다양한 구조: 다양한 구조(Fully Connected, Convolutional, Recurrent 등)를 통해 다양한 종류의 데이터를 처리할 수 있습니다.
<br><br>

### 심층 신경망(Deep Neural Network)의 종류
---
* Fully Connected Network (FCN): 인접 층의 노드가 완전히 연결된 기본적인 형태의 신경망입니다.
* Convolutional Neural Network (CNN): 이미지 데이터 처리에 특화된 신경망입니다. Convolution 연산과 Pooling 연산을 사용하여 이미지의 특징을 추출합니다.
* Recurrent Neural Network (RNN): 순차적인 데이터(텍스트, 음성 등) 처리에 특화된 신경망입니다. 이전 시점의 정보를 활용하여 현재 시점의 데이터를 처리합니다.
<br><br>

### 장단점
---
#### 장점
* 높은 성능: 복잡한 패턴을 학습하고 높은 수준의 추론 능력을 보여줍니다.
* Feature Extraction: 입력 데이터에서 유용한 특징을 자동으로 추출하여 학습에 활용합니다.
* 다양한 분야 적용: 이미지 인식, 자연어 처리, 음성 인식 등 다양한 분야에 적용 가능합니다.
#### 단점
* 학습 데이터: 학습에 많은 양의 데이터가 필요합니다.
* 계산 비용: 학습에 많은 계산 비용이 소요될 수 있습니다.
* Overfitting: 과적합(Overfitting)이 발생할 수 있습니다.
* Hyperparameter Tuning: 적절한 하이퍼파라미터를 찾는 것이 중요합니다.
<br><br>

### 심층 신경망(Deep Neural Network)의 과정
---
1. 입력(Input): 입력 데이터는 입력층(Input Layer)을 통해 신경망에 전달됩니다.
2. 가중치(Weight): 각 연결은 가중치를 가지며, 가중치는 입력 신호의 강도를 조절합니다.
3. 활성화 함수(Activation Function): 각 노드는 활성화 함수를 통해 입력 신호를 변환합니다. 활성화 함수는 비선형성을 추가하여 신경망의 표현력을 높입니다.
4. 은닉층(Hidden Layer): 은닉층은 입력 신호를 처리하고 특징을 추출하는 역할을 합니다. 여러 개의 은닉층을 거치면서 데이터는 점차 추상화되고 고차원적인 특징으로 변환됩니다.
5. 출력층(Output Layer): 출력층은 최종 결과를 출력합니다. 출력층의 노드 개수와 활성화 함수는 문제의 종류에 따라 달라집니다.
6. 손실 함수(Loss Function): 실제 출력과 정답을 비교하여 손실 값을 계산합니다. 손실 값은 신경망의 성능을 평가하는 지표로 사용됩니다.
7. 역전파(Backpropagation): 연쇄 법칙으로 손실의 기울기를 구하고 optimizer가 가중치를 업데이트합니다.
8. 반복(Iteration): 위 과정을 반복하며 학습을 진행합니다.
<br><br>

[Python, TensorFlow/Keras 활용]
```python
import tensorflow as tf

# 모델 정의
model = tf.keras.models.Sequential([
    tf.keras.layers.Input(shape=(28,28)),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(128, activation='relu'), # 은닉층
    tf.keras.layers.Dense(10, activation='softmax') # 출력층
])

# 모델 컴파일
model.compile(optimizer='adam',
              loss='categorical_crossentropy',
              metrics=['accuracy'])

# 데이터 준비
(x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
x_train, x_test = x_train / 255.0, x_test / 255.0 # 데이터 정규화
y_train = tf.keras.utils.to_categorical(y_train, num_classes=10) # One-hot encoding
y_test = tf.keras.utils.to_categorical(y_test, num_classes=10) # One-hot encoding

# 학습
model.fit(x_train, y_train, epochs=5, validation_split=0.1)

# 평가
loss, accuracy = model.evaluate(x_test, y_test, verbose=0)
print('Test Loss:', loss)
print('Test Accuracy:', accuracy)
```
<br><br>

### 심층 신경망(Deep Neural Network)사용 시 주의사항
---
* 데이터 전처리: 학습 데이터를 적절하게 전처리하는 것이 중요합니다. 결측값 처리, 이상치 제거, 데이터 정규화 등을 고려해야 합니다.
* Overfitting 방지: 과적합을 방지하기 위해 Dropout, Regularization, Early Stopping 등의 기법을 사용해야 합니다.
* Hyperparameter Tuning: 적절한 하이퍼파라미터(학습률, 배치 크기, 은닉층 개수, 노드 개수 등)를 찾는 것이 중요합니다. Grid Search, Random Search, Bayesian Optimization 등의 방법을 사용할 수 있습니다.
<br><br> 

## 예시: 이미지 레이블과 실제 패턴

이미지에서 사과와 복숭아를 구분하려면 실제 이미지와 검증된 레이블이 필요하다. np.random.rand로 두 클래스를 똑같은 분포에서 만들면 레이블과 특징 사이에 관계가 없다. 그런 데이터는 입력과 출력 형태를 확인하는 smoke test에는 사용할 수 있지만 실제 분류 학습 결과를 입증하지 못한다. 위 MNIST 예제는 28×28 이미지를 Flatten한 뒤 Dense로 처리하며 실제 학습에는 TensorFlow 설치와 데이터 다운로드가 필요하다. 이번 개정에서는 TensorFlow 학습을 실행하지 않고 아래의 로컬 내장 digits 예제로 원리를 검증한다.

## 실무 실험: 비선형 문제에서 은닉층의 역할

모든 층이 선형이면 여러 Dense 층을 쌓아도 전체는 하나의 선형 변환과 같다. XOR와 같은 비선형 결정 경계에서는 ReLU 등 비선형 활성화가 필요하다. 입력 64개, 은닉층 64개와 32개, 출력 10개의 분류 모델 파라미터 수는 (64+1)×64+(64+1)×32+(32+1)×10=6,570이다. 아래는 외부 이미지 다운로드 없는 scikit-learn 내장 digits로 MLP 실험을 실행한다.

![DNN 파라미터와 비선형성](/assets/images/editorial/ai-deep-neural-network-deep-dive.svg)

*input: d → Dense: d×h+h → logits: h×k+k*

~~~python
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score
X,y=load_digits(return_X_y=True)
xt,xv,yt,yv=train_test_split(X,y,test_size=.25,
                             stratify=y,random_state=42)
model=make_pipeline(StandardScaler(),MLPClassifier(
    hidden_layer_sizes=(64,32),max_iter=300,random_state=42))
model.fit(xt,yt)
net=model[-1]
print("parameters",sum(w.size+b.size for w,b in zip(net.coefs_,net.intercepts_)))
print("test accuracy",round(accuracy_score(yv,model.predict(xv)),3))
~~~

실제 측정 결과는 6,570개 파라미터와 독립 테스트 정확도 0.967이었다. 학습·검증의 목적을 구분하고 표준화 통계를 학습 데이터에서만 계산한다. 모델의 정확도는 해당 데이터 분할에 한정된다. 실제 이미지 분류에서는 증강이나 중복 이미지가 테스트와 겹치지 않게 한다. 입력값과 레이블이 독립인 무작위 사과/복숭아 배열은 학습 가능한 관계가 없으므로 실제 분류 성능의 근거가 되지 않는다. 역전파는 gradient 계산, optimizer는 파라미터 갱신을 수행한다.
