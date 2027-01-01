---
layout: single
lang: en
locale: en-US
title: "Hidden Markov models (HMM): forward evaluation, Viterbi decoding and learning in Python"
excerpt: "Model hidden state sequences and discrete emissions with an updated CategoricalHMM example."
description: "Model hidden state sequences and discrete emissions with an updated CategoricalHMM example."
permalink: /en/ai/hidden-markov-model/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is an HMM?

A hidden Markov model describes a stochastic temporal system whose states cannot be directly observed. For example, observed ice cream consumption gives indirect evidence about unrecorded hot or cold weather. An HMM relates hidden states and observed signals.

![Hidden Markov state transitions and emissions](https://github.com/user-attachments/assets/c948be52-229f-4b95-bd4b-be80d686dd2f)

Image source: [Hidden Markov model](https://en.wikipedia.org/wiki/Hidden_Markov_model).

## Markov assumptions and parameters

The first-order Markov assumption states that the current hidden state is conditionally independent of earlier hidden history given the immediately previous state. A standard HMM's observation is conditionally independent of other variables given its current state.

- States: hot (0) or cold (1).
- Observations: low, medium, high consumption (0,1,2).
- Transition matrix A: probability of next state given previous state.
- Emission matrix B: observation probability given hidden state.
- Initial distribution π.

Every probability row must be nonnegative and sum to one.

## Evaluation, decoding, learning

**Evaluation:** Forward recursion α_t(j)=B_j(o_t)∑_i α_(t-1)(i)A_ij sums over hidden paths. Summing final α gives observation likelihood. Implementations use log space or scaling for long sequences.

**Decoding:** Viterbi replaces sum with max and uses backpointers to recover the most likely full hidden path. Per-time posterior argmax differs from joint path decoding.

**Learning:** Baum-Welch (EM) computes posterior expected transition/emission counts, then updates parameter estimates. It can converge to local optima.

## Python evaluation and decoding

For individual categorical observations, use hmmlearn.CategoricalHMM rather than MultinomialHMM, which represents count vectors in current implementations.

```python
import numpy as np
from hmmlearn import hmm

model=hmm.CategoricalHMM(n_components=2,n_features=3,init_params="")
model.startprob_=np.array([.6,.4])
model.transmat_=np.array([[.7,.3],[.4,.6]])
model.emissionprob_=np.array([[.1,.4,.5],[.6,.3,.1]])
X=np.array([[0],[1],[2]])
print("likelihood",np.exp(model.score(X)))
logp,path=model.decode(X,algorithm="viterbi")
print("best path",path, "log probability",logp)
X2=np.array([[2],[1],[0]])
combined=np.vstack([X,X2])
print("joint log-likelihood",model.score(combined,lengths=[3,3]))
print("per-sequence log-likelihood",[model.score(a) for a in (X,X2)])
sample,states=model.sample(10,random_state=7)
print("sample",sample.ravel(),"states",states)
```

The sequence likelihood and Viterbi path probability differ. A score over concatenated sequences with lengths gives the joint log likelihood, not one score per sequence; evaluate individually if needed. Preserve lengths so transitions do not cross independent sequence boundaries.

## Fit parameters from observations

```python
sequences=[model.sample(50,random_state=i)[0] for i in range(20)]
data=np.vstack(sequences)
lengths=[len(s) for s in sequences]
learned=hmm.CategoricalHMM(n_components=2,n_features=3,n_iter=100,random_state=42)
learned.fit(data,lengths=lengths)
print(learned.startprob_)
print(learned.transmat_)
print(learned.emissionprob_)
```

Use sufficiently many sequences rather than estimating multiple transition/emission distributions from a handful of observations. Compare held-out likelihood, try several initializations and remember state labels may be permuted.

## Applications

HMMs have historical use in speech recognition, part-of-speech tagging, named entity extraction, DNA sequence analysis, activity recognition, market-regime analysis, weather modeling and manufacturing-state monitoring. Their assumptions should be checked: market prediction and clinical diagnostics do not follow merely from fitting a hidden-state model.

## References

- [hmmlearn tutorial](https://hmmlearn.readthedocs.io/en/stable/tutorial.html)
