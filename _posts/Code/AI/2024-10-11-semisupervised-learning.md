---
title: "[AI] 준지도 학습(Semi-Supervised Learning)의 기본 개념 정리(Python 샘플코드 포함)"
excerpt: Semisupervised Learning

categories:
  - AI
tags:
  - [AI, 준지도 학습, Semisupervised Learning]

toc: true
toc_sticky: true
 
date: 2024-11-12
last_modified_at: 2027-01-02
---

## 준지도 학습(Semi-Supervised Learning)의 개념
---
준지도 학습은 지도 학습과 비지도 학습의 중간 형태라고 볼 수 있습니다. 즉, 레이블(정답)이 있는 데이터와 레이블이 없는 데이터가 혼합된 데이터를 사용하여 모델을 학습시키는 방식입니다. 현실 세계의 많은 문제에서 레이블이 있는 데이터는 얻기 어렵거나 비용이 많이 드는 반면, 레이블이 없는 데이터는 상대적으로 풍부하게 존재합니다. 준지도 학습은 이러한 상황에서 유용하게 사용될 수 있습니다. 마치 선생님이 모든 문제의 정답을 알려주는 것이 아니라, 몇몇 문제의 정답만 알려주고 나머지는 학생들이 스스로 풀어보도록 유도하는 것과 같습니다. 주어진 몇 가지 정답을 통해 문제 해결의 방향을 파악하고, 나머지 문제들을 풀면서 학습 능력을 향상시키는 방식입니다.
<br><br>

![ProposedSemisupervisedLearningProcess](https://github.com/user-attachments/assets/5a711221-aabb-49f3-ad29-20950b64b703)
(출처 : https://www.geeksforgeeks.org/ml-semi-supervised-learning/)<br><br>


### 준지도 학습(Semi-Supervised Learning)이 필요한 이유
---
* 레이블링 비용 문제: 모든 데이터에 레이블을 붙이는 것은 시간과 비용이 많이 소요되는 작업입니다. 특히 이미지 인식, 자연어 처리 등 복잡한 문제에서는 전문가의 수작업이 필요하기 때문에 더욱 그렇습니다.
* 풍부한 비레이블 데이터 활용: 현실 세계에는 레이블이 없는 데이터가 훨씬 많습니다. 준지도 학습은 이러한 풍부한 데이터를 활용하여 모델의 성능을 향상시킬 수 있습니다.
* 지도 학습의 한계 극복: 레이블이 부족한 상황에서 지도 학습만으로는 좋은 성능을 내기 어렵습니다. 준지도 학습은 이러한 한계를 극복하는 데 도움이 될 수 있습니다.

<br><br>

### 준지도 학습의 대표 방식

- Self-Training: 소수 레이블을 이용해 기본 모델을 학습하고, 미라벨 훈련 데이터의 확신 높은 예측을 가짜 레이블로 채택한 뒤 다시 학습한다. 테스트 데이터는 제외한다.
- Co-Training: 서로 다른 의미 있는 특징 뷰에서 모델을 학습시키고 교차 예측을 활용한다. 두 뷰가 독립적인 정보를 충분히 제공하는지 평가한다.
- Label Propagation/Spreading: 그래프의 이웃 유사도를 바탕으로 레이블을 전파한다. 정답이 없는 표본을 -1로 표시하며 그래프의 연결이 잘못되면 오류도 전파된다.
- 생성 모델: 모델이 가정한 분포 및 레이블의 결합 관계를 이용한다. 단순 GMM 군집 ID는 실제 클래스 번호와 자동으로 일치하지 않는다.

### 활용과 검증
라벨 작성 비용이 큰 이미지, 문서, 센서 데이터 등에서 후보 방법으로 사용한다. 학습에 들어간 표본 전체에 대한 정확도가 아니라 별도의 테스트 세트에서 적은 라벨만 학습한 기준 모델과 비교한다. 아래 예시는 이 구분을 구현한다.

## 독립 검증 비교: 소수 라벨과 LabelSpreading

학습 데이터를 이용한 정확도는 일반화 평가가 아니다. 먼저 테스트를 분리하고 나머지 훈련 세트의 일부에만 라벨을 남긴다. LabelSpreading은 그래프 전파 알고리즘이며 초기 분류 모델을 다시 학습시키는 Self-Training과 구분한다. 아래는 두 방법을 동일한 표본으로 비교한다.

![준지도 학습: 가짜 라벨과 독립 시험](/assets/images/editorial/ai-semisupervised-learning-deep-dive.svg)

*10% 라벨 train → 90% unlabeled train → untouched test*

~~~python
import numpy as np
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.semi_supervised import LabelSpreading
from sklearn.metrics import balanced_accuracy_score
X,y=make_moons(n_samples=800,noise=.14,random_state=42)
xt,xv,yt,yv=train_test_split(X,y,test_size=.25,stratify=y,random_state=1)
scale=StandardScaler().fit(xt)
xt=scale.transform(xt);xv=scale.transform(xv)
rng=np.random.default_rng(9)
selected=np.concatenate([rng.choice(np.flatnonzero(yt==c),15,replace=False) for c in (0,1)])
semi=np.full(yt.shape,-1);semi[selected]=yt[selected]
base=KNeighborsClassifier(3).fit(xt[selected],yt[selected])
spread=LabelSpreading(kernel="knn",n_neighbors=10,alpha=.2).fit(xt,semi)
for name,m in [("labeled only",base),("label spreading",spread)]:
    print(name,round(balanced_accuracy_score(yv,m.predict(xv)),3))
~~~

측정: 라벨만 학습한 KNN 0.960, LabelSpreading 0.985의 balanced accuracy. 합성 moons의 고정 분할 결과다. 각 모델은 라벨 30개를 공통 사용하고 전파 모델만 나머지 훈련 특징을 활용한다. 그래프가 서로 다른 클래스의 밀집 영역을 잘못 연결하면 성능이 나빠질 수 있다. alpha는 초기 라벨 유지와 이웃 전파 사이의 정도를 조절한다. 실제 가짜 라벨에는 신뢰도 임계값, 클래스 불균형, 검증 데이터에 대한 효과와 확인 편향을 따로 기록한다. 테스트 라벨은 모델 선택에 반복 사용하지 않는다.
