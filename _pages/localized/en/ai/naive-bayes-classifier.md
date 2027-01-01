---
layout: single
lang: en
locale: en-US
title: "Naive Bayes classifiers: Bayes theorem, Gaussian, multinomial and Bernoulli models"
excerpt: "Derive conditional-independence classification and compare three variants using scikit-learn and Laplace smoothing."
description: "Derive conditional-independence classification and compare three variants using scikit-learn and Laplace smoothing."
permalink: /en/ai/naive-bayes-classifier/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is naive Bayes?

Naive Bayes is a probabilistic classifier based on Bayes' theorem. It is popular for document classification, spam filtering and sentiment analysis. The simplifying assumption is not unconditional independence, but conditional independence of features given the class.

![Illustration of naive Bayes classification](https://github.com/user-attachments/assets/8c69a417-4267-4c2a-a5c5-2b790f31c0e6)

Image source: [Understanding Naive Bayes](https://www.linkedin.com/pulse/understanding-naive-bayes-machine-learning-fundamental-aritra-pain/).

## Bayes' theorem and classification

```text
P(c|x) = P(x|c)P(c)/P(x)
P(x|c) = product_i P(x_i|c)  (conditional independence)
argmax_c P(c|x) = argmax_c [log P(c) + sum_i log P(x_i|c)]
```

P(c|x) is the posterior, P(x|c) the likelihood, P(c) the prior and P(x) the evidence. Because the evidence is the same for every class, use the numerator or log score to rank classes. Log computations help avoid floating-point underflow.

## Gaussian naive Bayes

GaussianNB models continuous features with class-conditional normal distributions and estimates their means and variances. This reproducible example compares synthetic continuous data and visualizes classification regions.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score

rng=np.random.default_rng(0)
X=np.vstack([rng.normal(0,1,(100,2)),rng.normal(5,1,(100,2))])
y=np.repeat([0,1],100)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.3,stratify=y,random_state=42)
model=GaussianNB().fit(Xtr,ytr)
print(accuracy_score(yte,model.predict(Xte)))
xx,yy=np.meshgrid(np.linspace(X[:,0].min()-1,X[:,0].max()+1,150),
                  np.linspace(X[:,1].min()-1,X[:,1].max()+1,150))
zz=model.predict(np.c_[xx.ravel(),yy.ravel()]).reshape(xx.shape)
plt.contourf(xx,yy,zz,alpha=.3)
plt.scatter(Xte[:,0],Xte[:,1],c=yte,edgecolor="k")
plt.title("Gaussian NB decision regions")
plt.show()
```

## Multinomial and Bernoulli naive Bayes

MultinomialNB uses nonnegative counts, suitable for word frequencies; BernoulliNB models binary feature presence/absence. A small balanced artificial text example demonstrates the difference without leaking vocabulary from evaluation inputs. For real metrics split data first and fit vectorizers within cross-validation.

```python
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB, BernoulliNB
from sklearn.pipeline import make_pipeline

texts=["win a free prize","claim your free reward","limited prize offer",
       "meeting schedule today","project meeting minutes","review project report"]
labels=[1,1,1,0,0,0]
queries=["free prize offer","project meeting"]
for binary,cls in [(False,MultinomialNB),(True,BernoulliNB)]:
    pipe=make_pipeline(CountVectorizer(binary=binary),cls(alpha=1))
    pipe.fit(texts,labels)
    print(cls.__name__,pipe.predict(queries))
```

The queries are expected to be classified as spam (1) and ordinary text (0). This is a demonstration of learning behavior, not a benchmark.

## Advantages and limitations

Training and inference are usually fast and efficient for high-dimensional sparse data; some tasks work with modest data. However, correlated features such as coffee and hot can cause double-counted evidence. Gaussian assumptions may be incorrect. Probability output is not necessarily well calibrated.

For unseen class-feature combinations, unsmoothed count models assign zero probability, suppressing the entire product. Laplace smoothing uses (count+α)/(total+αV), commonly α=1, with vocabulary size V. A word unseen in the entire training vocabulary is normally ignored by CountVectorizer rather than added dynamically.

## References
- [scikit-learn naive Bayes](https://scikit-learn.org/stable/modules/naive_bayes.html)
