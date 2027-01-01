---
title:  "[AI] 서포트 벡터 머신(Support Vector Machine)의 기본 개념 정리 (Python 샘플코드 포함)"
excerpt: Support Vector Machine

categories:
  - AI
tags:
  - [AI, 서포트 벡터 머신, Support Vector Machine, SVM]

toc: true
toc_sticky: true
 
date: 2024-11-12
last_modified_at: 2027-01-02
---

## 서포트 벡터 머신(Support Vector Machine)의 개념
---
Machine Learning을 배우면서 **"어떤 기준으로 데이터를 나누어야 가장 깔끔하게 분류할 수 있을까?"** 라는 고민을 해본 적 있으시다면 Support Vector Machine(SVM)은 바로 이 질문에 대한 해답을 제시하는 강력한 기계 학습 알고리즘입니다.

SVM은 데이터를 가장 효과적으로 분류하는 최적의 경계면을 찾는 것을 목표로 합니다. 마치 여러 개의 점들을 가장 깔끔하게 나누는 선을 긋는 것과 같다고 생각하면 됩니다. SVM은 1990년대에 개발되었지만, 여전히 많은 분야에서 뛰어난 성능을 보여주는 인기 있는 알고리즘입니다.
<br><br>

![Image](https://github.com/user-attachments/assets/27e9f52d-0de2-42ac-8e41-bcfb13efc842)
(출처 : https://hands-on.cloud/svm-python-tutorial/)<br><br>


### 서포트 벡터 머신(Support Vector Machine)의 특징
---
뛰어난 분류 성능: SVM은 복잡한 데이터도 효과적으로 분류할 수 있습니다. 특히 고차원 데이터에서 강점을 보입니다.
일반화 능력: SVM은 학습 데이터에만 의존하지 않고, 새로운 데이터에도 잘 적용되는 능력을 가지고 있습니다.
최적의 경계면: SVM은 데이터를 가장 효과적으로 나눌 수 있는 최적의 경계면을 찾습니다.
다양한 커널 함수: SVM은 다양한 커널 함수를 사용하여 비선형적인 데이터를 처리할 수 있습니다.
<br><br>

### 서포트 벡터 머신(Support Vector Machine)의 종류
---
* 선형 SVM: 데이터를 선형적으로 분류할 수 있는 경우 사용합니다.
비선형 SVM: 데이터를 비선형적으로 분류해야 하는 경우 사용합니다. 커널 함수를 사용하여 데이터를 고차원 공간으로 매핑하여 선형 분류를 수행합니다.
소프트 마진 SVM: 데이터가 완벽하게 선형으로 분류되지 않는 경우, 일부 데이터 포인트를 허용하는 마진을 사용합니다.
하드 마진 SVM: 데이터가 완벽하게 선형으로 분류되는 경우 사용합니다.
<br><br>

### 서포트 벡터 머신(Support Vector Machine)의 장단점
---
#### 장점
* 높은 분류 정확도: 다양한 데이터셋에서 뛰어난 분류 성능을 보여줍니다.
* 과적합 방지: 최대 마진을 가지는 경계면을 찾기 때문에 과적합을 완화하는 데 도움을 줄 수 있습니다.
* 다양한 커널 함수: 다양한 커널 함수를 사용하여 비선형적인 데이터를 처리할 수 있습니다.

#### 단점
* 계산 비용: 대규모 데이터셋의 경우 계산 비용이 많이 소요될 수 있습니다.
* 커널 선택: 적절한 커널 함수를 선택하는 것이 중요합니다.
* 블랙박스 모델: 모델의 작동 방식을 명확하게 설명하기 어렵습니다.
<br><br>

### 서포트 벡터 머신(Support Vector Machine)의 작동 과정
---

1. 데이터 표현: 데이터를 벡터 공간에 점으로 표현합니다. 각 점은 데이터의 특징을 나타냅니다.
2. 최적의 경계면 찾기: 데이터를 두 개의 클래스로 나누는 경계면을 찾습니다. 이때, 각 클래스와 경계면 사이의 거리를 최대한 멀리 떨어뜨리는 **최대 마진(maximum margin)**을 가지는 경계면을 찾습니다.
3. 서포트 벡터: 경계면의 마진에 닿거나 위반하는 등 최적화에서 활성화되는 데이터 포인트들을 **서포트 벡터(support vector)**라고 합니다. 이 서포트 벡터들이 경계면의 위치와 방향을 결정합니다.
4. 커널 함수: 데이터가 선형적으로 분류되지 않을 경우, **커널 함수(kernel function)**를 사용하여 데이터를 고차원 공간으로 매핑합니다. 이 고차원 공간에서 선형 분류를 수행합니다.
<br><br>

## 적용 시 주의사항

하드/소프트 마진은 선형/비선형 커널 여부와 독립적인 구분이다. 완전 분리 가능해도 이상치에 민감하다면 소프트 마진이 적합할 수 있다. 최대 마진이 과적합을 무조건 방지하지는 않으며 C와 커널 선택에 따라 일반화 오차가 달라진다. 데이터 스케일링·교차검증·독립 테스트를 함께 고려한다. 아래 실험으로 실제 차이를 비교한다.

## 실무 실험: 선형과 비선형 경계 비교

소프트 마진 SVM의 목표는 1/2 ||w||² + C Σξ_i 를 최소화하면서 y_i(w·x_i+b) ≥ 1−ξ_i와 ξ_i≥0을 만족하는 것이다. C가 커지면 훈련 오차의 벌점이 커져 복잡한 경계가 선택될 수 있다. RBF 커널 exp(−γ||x−x'||²)는 γ가 클 때 가까운 표본에 집중한다. 점 네 개로는 모델 일반화 성능을 판단하기 어렵기 때문에 두 초승달 형태 데이터를 고정 seed로 만들고 훈련·테스트를 분리한다.

![SVM 마진과 RBF 커널의 선택](/assets/images/editorial/ai-support-vector-machine-deep-dive.svg)

*스케일링: train만 fit → C와 gamma 교차 검증 → 독립 test*

~~~python
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import balanced_accuracy_score
X,y=make_moons(n_samples=600,noise=.18,random_state=42)
xt,xv,yt,yv=train_test_split(X,y,test_size=.3,stratify=y,random_state=7)
for kernel in ["linear","rbf"]:
    model=make_pipeline(StandardScaler(),SVC(kernel=kernel,C=1,gamma="scale"))
    model.fit(xt,yt)
    print(kernel,round(balanced_accuracy_score(yv,model.predict(xv)),3),
          model[-1].n_support_.sum())
~~~

실제로 고정 seed 실험에서 balanced accuracy는 linear 0.894와 RBF 0.956, 서포트 벡터 수는 각각 134와 85였다. 이 수치는 해당 합성 데이터 분할에서의 측정값이며 일반화할 수 없다. 표준화는 학습 데이터에만 fit하게 Pipeline에 넣는다. C·gamma를 고를 때는 훈련 내부 교차검증을 사용하고 최종 시험 세트는 한 번 평가한다. 서포트 벡터는 마진에 걸리거나 침범한 사례도 포함한다. 데이터가 아주 크면 커널 SVC의 학습 비용이 커지므로 LinearSVC 또는 커널 근사를 검토한다. [scikit-learn SVM](https://scikit-learn.org/stable/modules/svm.html).
