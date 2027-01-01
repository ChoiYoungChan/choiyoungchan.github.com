---
layout: single
lang: en
locale: en-US
title: "Artificial neural networks: neurons, activations, forward propagation and backpropagation"
excerpt: "Understand ANN architecture and train XOR correctly with NumPy; verify a Keras binary classifier on holdout data."
description: "Understand ANN architecture and train XOR correctly with NumPy; verify a Keras binary classifier on holdout data."
permalink: /en/ai/artificial-neural-network/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Artificial neural networks

Artificial neural networks (ANNs) are computing models inspired loosely by interconnected neurons. An ANN includes input, optional hidden and output layers. Each neuron transforms weighted inputs and a bias via an activation function. Learning weights allows prediction and classification.

![Input, hidden and output neurons](https://github.com/user-attachments/assets/8a6b2685-7bd6-4ad1-932a-f57c9bb23222)

Image source: [Artificial Neural Networks and applications](https://www.geeksforgeeks.org/artificial-neural-networks-and-its-applications/).

## Structure: weights, biases and activations

Input nodes receive feature values; hidden layers transform and extract representations; outputs represent task-specific results such as regression values or class scores.

```text
z = Σ_i w_i x_i + b
h = activation(z)
sigmoid(z) = 1/(1+exp(-z))
ReLU(z) = max(0,z)
tanh(z) ∈ (-1,1)
```

Weights express influence (including negative influence), biases shift the activation, and nonlinear activations enable complex patterns. Networks include MLPs, CNNs, RNNs and deep networks. Common applications include image and speech recognition, NLP, recommendation, and validated healthcare/finance modeling.

## Train XOR with forward and backward passes

The XOR labels are 0,1,1,0. A single linear boundary cannot separate XOR, so a nonlinear hidden layer is appropriate. This complete implementation corrects the older example's broadcasting, undefined loss and stale-gradient issues. For sigmoid output with binary cross-entropy, output-logit gradient is (p-y)/N; compute all gradients before changing weights.

```python
import numpy as np
rng=np.random.default_rng(42)
X=np.array([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y=np.array([[0.],[1.],[1.],[0.]])
W1=rng.normal(0,1,(2,4))
b1=np.zeros((1,4))
W2=rng.normal(0,1,(4,1))
b2=np.zeros((1,1))
def sigmoid(z):
    return 1/(1+np.exp(-np.clip(z,-40,40)))
def forward():
    h=sigmoid(X@W1+b1)
    p=sigmoid(h@W2+b2)
    return h,p
for step in range(10000):
    h,p=forward()
    loss=-np.mean(y*np.log(p+1e-12)+(1-y)*np.log(1-p+1e-12))
    d2=(p-y)/len(X)
    dW2=h.T@d2
    db2=d2.sum(axis=0,keepdims=True)
    d1=(d2@W2.T)*h*(1-h)
    dW1=X.T@d1
    db1=d1.sum(axis=0,keepdims=True)
    W2-=.5*dW2
    b2-=.5*db2
    W1-=.5*dW1
    b1-=.5*db1
    if step%2000==0:
        print(step,loss)
_,p=forward()
print(np.round(p.ravel(),3), (p.ravel()>=.5).astype(int))
```

The model should reduce loss and learn the XOR predictions (0,1,1,0) for this initialization. These are training cases, not a generalization test. Inspect actual printed predictions and loss; alternative random seeds may converge differently.

## Keras binary classification

```python
import numpy as np
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.model_selection import train_test_split

keras.utils.set_random_seed(7)
rng=np.random.default_rng(7)
X=rng.random((1000,2))
y=(X[:,0]+X[:,1]>1).astype(int)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
model=keras.Sequential([keras.Input(shape=(2,)),
                        layers.Dense(8,activation="relu"),
                        layers.Dense(1,activation="sigmoid")])
model.compile(loss="binary_crossentropy",optimizer="adam",metrics=["accuracy"])
model.fit(Xtr,ytr,epochs=30,batch_size=32,validation_split=.2,verbose=0)
print(model.evaluate(Xte,yte,verbose=0))
```

Use validation for training monitoring and a held-out test set rather than evaluating on the same 1,000 points used for training. Accuracy indicates threshold classification performance, while probability calibration is a separate concern.

## Practical notes

Choose activation and objective to match outputs; inspect tensor shapes, avoid numerical overflow, and verify gradient signs or compare with automatic differentiation. Keep the training and evaluation datasets separate. In important domains, accuracy alone is insufficient for deployment.

## References
- [TensorFlow Keras](https://www.tensorflow.org/guide/keras)
