---
layout: single
lang: en
locale: en-US
title: "Supervised learning: classification, regression, preprocessing and deployment"
excerpt: "Build a supervised model with preprocessing pipelines and holdout validation; fit a simple linear regression."
description: "Build a supervised model with preprocessing pipelines and holdout validation; fit a simple linear regression."
permalink: /en/ai/supervised-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is supervised learning?

Supervised learning uses inputs with known labels or targets. A model learns a relationship and predicts outcomes on unseen inputs, much as practice questions with answers prepare a student for a test. It must generalize, not merely memorize training examples.

![Supervised learning process](https://github.com/user-attachments/assets/583d7ce2-06ef-4f35-b580-5e2ba672e0ef)

Image source: [Supervised and unsupervised learning](https://www.geeksforgeeks.org/supervised-unsupervised-learning/).

## Classification and regression

Classification predicts predefined categories (spam/normal, animal classes). Regression predicts continuous values (house price, temperature). Logistic regression, support vector machines and decision trees are common classifiers; linear, polynomial and Ridge regression are regression options.

## Workflow from data to deployment

1. Gather features and matching target labels; inspect missing values and incorrect labels.
2. Split training and testing before preprocessing. Impute missing numeric values, encode categorical variables and scale as needed using training data only.
3. Choose candidate model based on task and validation results.
4. Train the model.
5. Evaluate on unseen data: accuracy, precision/recall for classification, MSE or MAE for regression.
6. Deploy the complete preprocessing/model pipeline, monitor changes and validate real inputs.

## Classify and save a model

This complete script generates the example data instead of depending on a missing CSV. It fits preprocessing inside the training pipeline and handles unseen categorical values safely.

```python
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
import joblib

rng=np.random.default_rng(42)
X=pd.DataFrame({"feature1":rng.normal(size=200),
                "feature2":rng.normal(size=200),
                "feature3":rng.choice(["A","B"],200)})
y=(X.feature1+X.feature2+.5*(X.feature3=="A")>0).astype(int)
X.loc[::13,"feature1"]=np.nan
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
num=make_pipeline(SimpleImputer(strategy="median"),StandardScaler())
cat=make_pipeline(SimpleImputer(strategy="most_frequent"),
                  OneHotEncoder(handle_unknown="ignore"))
pre=ColumnTransformer([("num",num,["feature1","feature2"]),
                       ("cat",cat,["feature3"])])
model=make_pipeline(pre,LogisticRegression(max_iter=1000))
model.fit(Xtr,ytr)
print(classification_report(yte,model.predict(Xte)))
joblib.dump(model,"classifier.joblib")
loaded=joblib.load("classifier.joblib")
print(loaded.predict(pd.DataFrame({"feature1":[1.0],"feature2":[2.0],
                                   "feature3":["C"]})))
```

A real CSV can replace synthetic X and y with a pandas.read_csv result. Save the entire pipeline so deployed inputs receive identical preprocessing. joblib artifacts must only be loaded from a trusted origin, because loading serialized Python objects can execute code.

## Regression and visualization

```python
import numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
x=np.array([[1],[2],[3],[4],[5]])
y=np.array([2,4,5,4,5])
model=LinearRegression().fit(x,y)
q=np.array([[6]])
p=model.predict(q)
print("prediction",p,"slope",model.coef_,"intercept",model.intercept_)
plt.scatter(x,y,label="Training")
plt.plot(x,model.predict(x),label="Fit")
plt.scatter(q,p,marker="x",label="New prediction")
plt.legend()
plt.show()
```

This example fits a line to five data points and predicts a new x=6. The expected slope is 0.6, intercept 2.2 and prediction 5.8. It illustrates fitting, not reliable out-of-sample validation. Larger production datasets should be split independently, and residuals and uncertainty assessed.

## Applications

Image recognition, text classification, translation, sentiment analysis, healthcare research, risk modeling and forecasting. Data quality and independent validation determine whether a model is useful under actual operating conditions.

## References

- [scikit-learn supervised learning](https://scikit-learn.org/stable/supervised_learning.html)
- [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)
