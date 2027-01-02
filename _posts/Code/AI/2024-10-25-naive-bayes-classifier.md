---
title: "[AI] 나이브 베이즈 분류기(Naive Bayes Classifier)의 기본 개념 정리 (Python 샘플코드 포함)"
excerpt: Naive Bayes Classifier

categories:
  - AI
tags:
  - [AI, 나이브 베이즈 분류기, Naive Bayes Classifier]

toc: true
toc_sticky: true
 
date: 2024-11-12
last_modified_at: 2027-01-02
---

## 나이브 베이즈 분류기(Naive Bayes Classifier)의 개념
---
머신러닝의 중요한 분류 알고리즘 중 하나인 나이브 베이즈 분류기는 베이즈 정리(Bayes' theorem)에 기반한 확률적 분류 알고리즘입니다. 특히 텍스트 분류, 스팸 메일 필터링, 감성 분석 등 다양한 분야에서 효과적으로 사용됩니다. "나이브(Naive)"라는 이름은 이 알고리즘이 클래스가 주어진 경우 모든 특성(feature)이 조건부 독립적이라고 가정하는 데서 유래합니다. 이 가정이 실제로는 다소 단순화된 가정이지만, 그럼에도 불구하고 나이브 베이즈 분류기는 많은 경우에 좋은 성능을 보여줍니다.
<br><br>

![Image](https://github.com/user-attachments/assets/8c69a417-4267-4c2a-a5c5-2b790f31c0e6)
(출처 : https://www.linkedin.com/pulse/understanding-naive-bayes-machine-learning-fundamental-aritra-pain/)<br><br>


### 베이즈 정리 (Bayes' theorem)
---
나이브 베이즈 분류기는 주어진 입력 데이터 x가 특정 클래스 c에 속할 확률 P(c|x)를 계산합니다. 베이즈 정리를 적용하면 다음과 같이 됩니다.

P(c|x) = [P(x|c) * P(c)] / P(x)

여기서 각 용어의 의미는 다음과 같습니다.

* P(c|x): 사후 확률(posterior probability). 입력 데이터 x가 주어졌을 때 클래스 c일 확률. 우리가 구하고자 하는 값입니다.
* P(x|c): 가능도(likelihood). 클래스 c가 주어졌을 때 입력 데이터 x가 나타날 확률.
* P(c): 사전 확률(prior probability). 클래스 c가 나타날 확률.
* P(x): 증거(evidence). 입력 데이터 x가 나타날 확률.
x는 여러 개의 특성 (x₁, x₂, ..., xₙ)으로 이루어져 있다고 가정합니다. 나이브 베이즈 분류기는 클래스가 주어진 경우 모든 특성이 조건부 독립적이라고 가정하므로, P(x|c)는 다음과 같이 분해될 수 있습니다.

P(x|c) = P(x₁|c) * P(x₂|c) * ... * P(xₙ|c)

따라서, 최종적인 식은 다음과 같습니다.

P(c|x) = [P(c) * Π P(xᵢ|c)] / P(x) (i = 1 to n)

분류를 수행할 때는 모든 클래스 c에 대해 P(c|x)를 계산하고, 가장 높은 확률을 가진 클래스를 선택합니다. 분모 P(x)는 모든 클래스에 대해 동일하므로, 비교할 때는 분자 부분만 계산하면 됩니다.

<br><br>

### 나이브 베이즈 분류기의 종류
---
1. 가우시안 나이브 베이즈 (Gaussian Naive Bayes)<br>
특성이 연속적인 값을 가지며, 가우시안 분포(정규 분포)를 따른다고 가정할 때 사용합니다. 예를 들어, 키, 몸무게, 시험 점수 등 연속적인 값을 가지는 데이터에 적합합니다.


<br>

2. 다항 나이브 베이즈 (Multinomial Naive Bayes)<br>
특성이 이산적인 값을 가지며, 다항 분포를 따른다고 가정할 때 사용합니다. 주로 텍스트 분류 (단어 빈도수 등)에 적합합니다.


<br>

3. 베르누이 나이브 베이즈 (Bernoulli Naive Bayes)<br>
특성이 이진 값(0 또는 1)을 가지며, 베르누이 분포를 따른다고 가정할 때 사용합니다. 텍스트 분류에서 단어의 출현 여부 (존재하면 1, 존재하지 않으면 0)를 나타낼 때 유용합니다.


<br><br>

### 나이브 베이즈 분류기(Naive Bayes Classifier)의 장단점
---
#### 장점
* 구현이 간단하고 계산 속도가 빠릅니다. 베이즈 정리를 기반으로 비교적 간단한 계산을 수행하기 때문에, 다른 복잡한 알고리즘에 비해 학습 및 예측 속도가 빠릅니다.
* 비교적 적은 데이터로도 좋은 성능을 보일 수 있습니다. 특히, 특성들이 독립이라는 가정이 어느 정도 만족되는 경우, 적은 데이터로도 효율적인 학습이 가능합니다.
* 고차원 데이터에 효과적입니다. 특성의 수가 많은 데이터셋에서도 계산 효율성을 유지하며 좋은 성능을 보일 수 있습니다.
* 텍스트 분류에 특히 강점을 보입니다. 단어 빈도수와 같은 이산적인 특성을 다루는 데 적합하여, 스팸 메일 필터링, 문서 분류 등에 효과적으로 사용됩니다.

#### 단점
* 특성 간의 독립성을 가정하기 때문에, 특성 간의 상관 관계가 강한 경우에는 성능이 저하될 수 있습니다. 예를 들어, "뜨겁다"와 "커피"라는 단어는 함께 등장할 확률이 높지만, 나이브 베이즈는 이 둘을 독립적인 특성으로 간주하여 실제 의미를 제대로 반영하지 못할 수 있습니다.
* 학습 데이터에 없는 특성 값이 테스트 데이터에 나타나는 경우, 확률이 0이 되어 문제가 발생할 수 있습니다 (제로 빈도 문제). 예를 들어, 학습 데이터에 "스마트폰"이라는 단어가 한 번도 등장하지 않았는데, 테스트 데이터에 "새로운 스마트폰"이라는 문장이 나타나면, "스마트폰"의 해당 클래스의 결합 확률이 0으로 계산되는 문제가 발생할 수 있습니다.
* 연속형 데이터의 경우, 데이터의 분포를 가정해야 합니다. 가우시안 나이브 베이즈의 경우 정규 분포를 가정하는데, 실제 데이터가 정규 분포를 따르지 않는 경우 성능이 저하될 수 있습니다.
<br><br> 

### 제로 빈도 문제 해결: 라플라스 스무딩 (Laplace Smoothing)
---
제로 빈도 문제는 라플라스 스무딩(또는 가산 스무딩)을 통해 해결할 수 있습니다. 라플라스 스무딩은 모든 특성의 빈도에 작은 값(보통 1)을 더해줌으로써 확률이 0이 되는 것을 방지합니다. 이렇게 하면 학습 데이터에 없는 특성이 나타나더라도 확률이 0이 되지 않고, 모델의 일반화 성능을 향상시킬 수 있습니다.
<br><br>

![학습 문서 → 어휘 → 클래스별 빈도 + α → log likelihood 합산 → argmax 클래스](/assets/images/editorial/ai-naive-bayes-classifier-deep-dive.svg)

## 조건부 독립과 로그 확률

독립 가정은 클래스가 주어졌을 때의 조건부 독립입니다. 모든 특성이 무조건 독립이라는 의미는 아닙니다. 문서 분류에서는 클래스별 단어 빈도 n(c,w)에 대해 P(w|c)=(n(c,w)+α)/(N(c)+αV)로 추정합니다. α=1이면 라플라스 스무딩입니다. 학습 어휘에 없는 단어는 CountVectorizer가 무시한다는 점도 구별해야 합니다. 확률을 직접 곱하면 언더플로가 날 수 있으므로 log P(c)+Σ xᵢ log P(wᵢ|c)를 비교합니다. GaussianNB는 연속형 특성별 평균과 분산을 추정하고, BernoulliNB는 출현뿐 아니라 미출현 정보도 사용합니다.

### 문서 분류 실습: 벡터화까지 Pipeline 안에

원래 5개 문서 예시는 소수 클래스 샘플이 단 하나라 평가가 불안정하고 전체 데이터를 먼저 벡터화해 검증 어휘가 새어 나갑니다. 아래는 고정된 독립 테스트 문서로 분류 흐름을 확인하는 작은 합성 예제입니다. 실제 수치로 일반화 성능을 주장하지 않습니다. 


```python
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB, BernoulliNB
import numpy as np
train=["invoice payment due","invoice balance payment","payment receipt invoice",
       "server error timeout","server crash error","timeout error service"]
y=[0,0,0,1,1,1]
test=["invoice payment","server timeout","payment receipt","error crash"]
for binary,clf in [(False,MultinomialNB(alpha=1)),(True,BernoulliNB(alpha=1))]:
    p=make_pipeline(CountVectorizer(binary=binary),clf)
    p.fit(train,y)
    pred=p.predict(test)
    assert pred.tolist()==[0,1,0,1]
    assert np.allclose(p.predict_proba(test).sum(axis=1),1)
    print(type(clf).__name__,pred)

```

예상 출력은 두 분류기 모두 `[0 1 0 1]`입니다. 운영에선 시간 순서나 고객 그룹별 분할, 분류별 precision/recall을 확인하고, 확률을 의사결정 비용으로 사용할 때 별도 calibration을 검토합니다. [공식 설명](https://scikit-learn.org/stable/modules/naive_bayes.html)

### 손계산으로 스무딩 이해하기

클래스 A에서 invoice 3회와 payment 2회, 클래스 B에서 server 3회와 error 2회 등장했다고 가정합니다. 어휘가 4개이고 라플라스 α=1이면 A에서 invoice는 4/9, error는 1/9입니다. B의 invoice는 1/9, error는 3/9입니다. 동일 prior에서 invoice 단독 문서는 A 쪽 점수가 높습니다. 확률을 단순하게 독립 곱한 값은 실제 데이터에서 과도한 자신감을 보일 수 있습니다. 예를 들어 동일한 특성을 두 번 입력하면 같은 증거를 두 번 센 셈입니다.

| 입력 형태 | 모델 | 실무 확인 |
|---|---|---|
| 단어 등장 횟수 | MultinomialNB | 음수 특성이 들어가지 않는지 |
| 단어 존재 여부 | BernoulliNB | 누락/출현 양쪽 정보 |
| 연속 측정치 | GaussianNB | 분포와 분산 안정성 |

정상 문서를 잘못 필터링하는 비용이 큰 시스템에서는 정확도보다 정상 문서의 거짓 양성 비율을 따로 보고, 확률 보정과 임계값 선택은 학습 데이터 내부 검증에서 수행합니다.

### 연속형 특성 예제: Iris의 GaussianNB

꽃받침과 꽃잎 길이 등 연속형 측정값의 분류에서는 GaussianNB를 적용할 수 있습니다. 학습/테스트를 층화로 분리하고 분류별 재현율 평균을 확인합니다. 분산이 매우 작은 특성은 var_smoothing 설정과 측정 오차를 함께 확인합니다.

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import balanced_accuracy_score
X,y=load_iris(return_X_y=True)
Xtr,Xte,ytr,yte=train_test_split(X,y,stratify=y,test_size=.3,random_state=42)
m=GaussianNB().fit(Xtr,ytr)
score=balanced_accuracy_score(yte,m.predict(Xte))
print(round(score,3))
assert score>.8
```

[Top](#){: .btn .btn--primary }{: .align-right}
