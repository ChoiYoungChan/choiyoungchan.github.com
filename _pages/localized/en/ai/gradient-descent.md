---
layout: single
lang: en
locale: en-US
title: "Gradient descent: learning rate and batch, stochastic, mini-batch optimization"
excerpt: "Derive gradient descent for linear regression and compare different batch sizes in a reproducible Python experiment."
description: "Derive gradient descent for linear regression and compare different batch sizes in a reproducible Python experiment."
permalink: /en/ai/gradient-descent/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is gradient descent?

Gradient descent is an iterative optimization algorithm for minimizing a differentiable objective. In machine learning, this often means minimizing prediction loss. Picture moving downhill on a foggy mountain; the local slope indicates the direction of steepest increase, so step opposite it. Nonconvex objectives do not guarantee that the valley found is globally best.

![Gradient descent and learning-rate illustration](https://github.com/user-attachments/assets/1e2b3280-8e2a-4789-9588-7165ef9bbad8)

Image source: [Understanding gradient descent](https://www.linkedin.com/pulse/understanding-gradient-descent-algorithm-its-role-linear-mhango-kjbvf/).

## Gradient and learning rate

A gradient is the vector of partial derivatives. The update is w_new=w_old-η∇L(w_old). Learning rate η determines step size: too large can overshoot or diverge, too small can converge slowly. Learning-rate schedules can reduce step size over time.

For linear regression with bias included by augmenting X with a column of ones:

```text
prediction = X_b θ
L(θ) = ||X_b θ-y||²/n
∇L(θ) = (2/n) X_b^T (X_b θ-y)
```

Initialize weights, compute loss gradient, step opposite gradient and repeat. On a convex quadratic, convergence depends on step size relative to curvature.

## Batch, stochastic and mini-batch variants

| Method | Samples per step | Tradeoff |
| --- | --- | --- |
| Batch GD | Entire train dataset | Stable full gradient, expensive step |
| SGD | One sampled point | Cheap noisy update |
| Mini-batch | Small subset | Combines vectorization and stochasticity |

Compare methods with identical data and initialization in a complete runnable script. All methods use the same number of epochs, which is not the same number of updates; log both for a fair time comparison.

```python
import numpy as np
import matplotlib.pyplot as plt

rng=np.random.default_rng(42)
X=2*rng.random((100,1))
y=4+3*X+rng.normal(size=(100,1))
Xb=np.c_[np.ones((len(X),1)),X]
initial=np.zeros((2,1))

def train(batch_size,epochs,lr,decay=False):
    theta=initial.copy()
    step=0
    order_rng=np.random.default_rng(9)
    history=[]
    for _ in range(epochs):
        order=order_rng.permutation(len(X))
        for start in range(0,len(X),batch_size):
            ids=order[start:start+batch_size]
            xb,yb=Xb[ids],y[ids]
            grad=2*xb.T@(xb@theta-yb)/len(ids)
            eta=lr/(1+.001*step) if decay else lr
            theta-=eta*grad
            step+=1
        history.append(np.mean((Xb@theta-y)**2))
    return theta,history

for name,batch,lr,decay in [
    ("Batch",100,.1,False),("SGD",1,.03,True),("Mini-batch",20,.05,False)]:
    theta,loss=train(batch,200,lr,decay)
    print(name,theta.ravel(),loss[-1])
    plt.plot(loss,label=name)
plt.yscale("log")
plt.xlabel("Epoch")
plt.ylabel("MSE")
plt.legend()
plt.show()

print("Least-squares solution:",np.linalg.lstsq(Xb,y,rcond=None)[0].ravel())
```

The parameters should approach the least-squares fit to noisy data, near the generating intercept 4 and slope 3 but not exactly equal. The closed-form least-squares result is a numerical reference. Batch loss usually moves smoothly, while SGD may fluctuate; learning-rate decay can stabilize its later updates. The plotted loss shows behavior per epoch.

## Practice

Use training loss to diagnose optimization, validation loss to choose hyperparameters, and final independent test for generalization. Standardize strongly unequal feature scales and inspect loss for divergence. For deeper models, momentum and adaptive optimizers such as Adam may improve optimization, but require their own settings and verification.
