---
title: "[AI] 지도 학습(Supervised Learning)의 기본 개념 정리(Python 샘플코드 포함)"
excerpt: Supervised Learning

categories:
  - AI
tags:
  - [AI, 지도 학습, Supervised Learning]

toc: true
toc_sticky: true
 
date: 2024-11-12
last_modified_at: 2027-01-02
---

## 지도 학습(Supervised Learning)의 개념
---
지도 학습은 마치 선생님이 학생에게 정답을 알려주면서 가르치는 것과 같습니다. <br>
즉, 입력 데이터(Input Data)와 그에 대한 정답(Label 또는 Target)이 함께 제공되는 데이터를 사용하여 모델을 학습시키는 방식입니다. 모델은 주어진 입력 데이터와 정답 사이의 관계를 학습하여, 새로운 입력 데이터가 주어졌을 때 정답을 예측할 수 있게 됩니다. <br>
마치 시험 문제를 풀기 전에 모의고사 문제를 풀어보는 것과 같습니다. 
모의고사 문제와 정답을 통해 문제 유형을 익히고 실전 시험에서 좋은 성적을 거둘 수 있도록 준비하는 것과 같은 원리입니다.
<br><br>

![Supervised-learning](https://github.com/user-attachments/assets/583d7ce2-06ef-4f35-b580-5e2ba672e0ef)
(출처 : https://www.geeksforgeeks.org/supervised-unsupervised-learning/)<br><br>


### 지도 학습(Supervised Learning)의 종류
---
지도 학습은 크게 두 가지 유형으로 나눌 수 있습니다.

* 분류 (Classification): 입력 데이터를 미리 정의된 여러 개의 클래스(Class) 중 하나로 분류하는 문제입니다. 예를 들어, 이메일이 스팸인지 아닌지 분류하는 문제, 사진 속의 동물이 고양이인지 개인지 분류하는 문제 등이 분류 문제에 해당합니다.
* 회귀 (Regression): 입력 데이터에 대해 연속적인 숫자 값을 예측하는 문제입니다. 예를 들어, 집의 크기, 위치, 건축 연도 등의 정보를 이용하여 집 가격을 예측하는 문제, 날씨 정보를 이용하여 내일의 기온을 예측하는 문제 등이 회귀 문제에 해당합니다.

<br><br>

### 지도 학습의 과정

1. 문제를 정의하고 예측 시점에 접근할 수 있는 특징과 정답을 정한다. 예측할 값이나 미래 정보가 특징에 섞이지 않게 한다.
2. 데이터를 수집한 뒤 훈련/검증/최종 시험으로 나눈다. 시간 또는 사용자별 반복 측정이 있는 경우 그 단위로 분리한다.
3. 수치형 결측 처리·스케일링, 범주형 인코딩을 담당하는 전처리기를 훈련 데이터만으로 학습한다.
4. 분류에서는 LogisticRegression, SVC, DecisionTreeClassifier 등을, 회귀에서는 LinearRegression, Ridge 등을 비교한다. 분류의 레이블을 연속값 회귀의 타깃과 혼동하지 않는다.
5. 검증 데이터로 모델 선택 및 임계값을 결정하고 최종 시험에서 분류에는 balanced accuracy, precision/recall, 회귀에는 MSE/MAE 등을 평가한다.
6. 배포 시 학습된 전처리기와 예측기를 동일한 Pipeline으로 저장하고, 입력 스키마와 모델 버전을 기록한다.

예를 들어 5개 입력값으로 선형 관계를 학습하는 아래 코드는 예측 식을 이해하기 위한 실습이다. 동일 데이터로 평가하는 성능 검증은 아니다.

~~~python
import numpy as np
from sklearn.linear_model import LinearRegression
X=np.array([[1],[2],[3],[4],[5]])
y=np.array([2,4,5,4,5])
m=LinearRegression().fit(X,y)
print("slope",m.coef_,"intercept",m.intercept_)
print("prediction",m.predict([[6]]))
~~~

## 실전 예제: 새 범주와 결측치를 포함한 분류

전처리를 전체 데이터에 먼저 fit하면 테스트 데이터의 평균이나 범주 정보가 학습에 들어갈 수 있다. 모델과 전처리기를 Pipeline으로 묶고, 학습에 없던 범주와 결측치를 처리하는 방법을 명확히 정한다. 아래 독립 예시는 숫자와 문자열이 있는 합성 주문 데이터를 분류하며 외부 서비스를 사용하지 않는다.

![지도 학습의 전처리 계약](/assets/images/editorial/ai-supervised-learning-deep-dive.svg)

*train/test 분할 → ColumnTransformer + fit → unseen category 예측*

~~~python
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import balanced_accuracy_score
rng=np.random.default_rng(42)
amount=rng.normal(100,30,400)
group=rng.choice(["retail","dealer"],400)
y=(amount+20*(group=="dealer")>110).astype(int)
X=pd.DataFrame({"amount":amount,"group":group})
X.loc[::25,"amount"]=np.nan
train,test,yt,yv=train_test_split(X,y,test_size=.25,stratify=y,random_state=42)
prep=ColumnTransformer([
    ("num",make_pipeline(SimpleImputer(strategy="median"),StandardScaler()),["amount"]),
    ("cat",OneHotEncoder(handle_unknown="ignore"),["group"])])
pipe=make_pipeline(prep,LogisticRegression(max_iter=500))
pipe.fit(train,yt)
print("balanced accuracy",round(balanced_accuracy_score(yv,pipe.predict(test)),3))
print("unknown category",pipe.predict(pd.DataFrame({"amount":[120.],"group":["new"]})))
~~~

이 실행의 balanced accuracy는 0.990, 새 범주의 예측은 [1]이었다. 합성 데이터 결과이므로 실제 주문 모델의 성능을 의미하지 않는다. 예측 시에도 학습된 동일한 전처리와 모델 객체를 사용한다. OneHotEncoder의 handle_unknown="ignore"는 처음 보는 범주를 모두 0으로 표현하는 정책이며, 실제 도메인에서 오류 처리나 별도 범주가 적합할 수 있다. 최종 테스트를 하이퍼파라미터 선택에 쓰지 않는다. joblib 모델 파일은 신뢰할 수 있는 출처만 읽는다. [scikit-learn Pipeline/ColumnTransformer](https://scikit-learn.org/stable/modules/compose.html).
