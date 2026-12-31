---
title: "[AI] 업무 자동화 AI의 정확도 측정: Golden Dataset과 Precision·Recall"
excerpt: "문서에서 필요한 정보를 추출하는 AI의 업무 정확도를 정답 데이터셋과 필드 단위 정밀도·재현율로 측정하는 방법을 설명합니다."
categories:
  - AI
tags:
  - "LLM Evaluation"
  - "Golden Dataset"
  - "Precision"
  - "Recall"
  - "Python"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2026-12-31
permalink: /ai/llm-extraction-golden-dataset-evaluation/
---

## AI가 정상적으로 결과를 출력한다는 것과 결과가 정확하다는 것은 다릅니다

AI를 이용해 계약서에서 만료 날짜를 추출하거나 상품 목록에서 SKU, 가격 등을 분류하는 자동화 시스템을 개발할 수 있습니다. 그러나 매번 정상 형식으로 결과를 출력한다고 그 내용까지 정확한 것은 아닙니다.

텍스트에서 정보를 추출하는 시스템이라면 **실제 정답과 모델의 출력을 비교하는 작업별 평가 기준**이 필요합니다.

## Golden Dataset 준비하기

Golden Dataset은 시스템이 수행해야 할 작업의 입력과 기대 결과를 검증된 상태로 정리한 데이터셋입니다. 가상 상품 목록에서 제품 코드와 단가를 추출하는 작업이라면 다음 데이터를 준비할 수 있습니다.

| 원본 | 정답 |
| --- | --- |
| A001 / 12,000원 | SKU=A001, 가격=12000 |
| A002 / 단가 미기재 | SKU=A002, 가격 없음 |
| 상품명: 예제 제품 | SKU 없음, 가격 없음 |

누락된 정보를 모델이 임의로 만들어내면 안 된다는 조건도 평가 대상입니다.

## Precision과 Recall

정밀도(Precision)는 모델이 반환한 항목 중 실제로 정답인 비율입니다. 재현율(Recall)은 실제 정답 중 모델이 찾아낸 비율입니다.

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
```

- TP: 올바르게 찾아낸 항목
- FP: 반환했지만 잘못된 항목
- FN: 찾아야 했지만 누락된 항목

정밀도가 낮다면 잘못된 정보가 저장될 위험이 크고, 재현율이 낮다면 정상 정보를 많이 놓친다는 뜻입니다.

## Python으로 실제 추출 결과 평가하기

다음은 문서마다 정답 필드 집합과 AI의 예시 결과를 비교하는 코드입니다.

```python
expected = [
    {("sku", "A001"), ("price", "12000")},
    {("sku", "A002")},
    set()
]

predicted = [
    {("sku", "A001"), ("price", "12000")},
    {("sku", "A002"), ("price", "18000")},
    {("sku", "A003")}
]

if len(expected) != len(predicted):
    raise ValueError("Each document must have a prediction")

tp = fp = fn = 0
for truth, output in zip(expected, predicted):
    tp += len(truth & output)
    fp += len(output - truth)
    fn += len(truth - output)

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

print(f"TP={tp}, FP={fp}, FN={fn}")
print(f"Precision={precision:.2f}")
print(f"Recall={recall:.2f}")
print(f"F1={f1:.2f}")
```

예상 결과:

```text
TP=3, FP=2, FN=0
Precision=0.60
Recall=1.00
F1=0.75
```

정답을 하나도 놓치지 않아 재현율은 100%입니다. 하지만 원본에 없는 가격과 SKU를 생성했기 때문에 정밀도는 60%입니다. 재현율만 보고 높다고 판단하면 허위 상품 정보가 실제로 저장될 수 있습니다. 위 코드는 필드-값 쌍 단위 micro 집계이며, 정답을 표준화한 뒤 비교하는 것을 권장합니다.

## RAG 검색 결과 평가에도 적용할 수 있습니다

예를 들어 질문에 대한 정답이 포함된 문서 ID가 `{doc1, doc3}`이고 검색 엔진이 `{doc1, doc2, doc3}`을 반환했다면 정밀도는 2/3, 재현율은 2/2입니다.

상위 K개만 평가하는 경우 Precision@K, Recall@K를 사용할 수 있습니다. 순위까지 평가하려면 MRR 또는 nDCG 같은 지표를 추가합니다. 검색 정확도가 높더라도 생성 답변의 근거 일치는 별도로 평가해야 합니다.

## 테스트 데이터셋을 어떻게 구성해야 할까요?

정상 예제 외에 빈 필드, 여러 날짜가 포함된 문서, 표기가 다른 동일 상품, 정답이 없는 질문, 해상도가 낮은 스캔 문서도 포함합니다. 평가 데이터에 맞추어 계속 수정하면 해당 데이터에만 작동하도록 최적화될 수 있습니다. 따라서 개선에 사용한 데이터와 최종 검증 데이터를 분리해야 합니다.

실제 서비스에서는 정밀도와 재현율, 필수 필드 정확도, 허위 데이터 생성률 등을 함께 확인하는 것이 좋습니다.

## 참고 자료

- [scikit-learn: Precision-Recall](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html)
- [AI JSON 응답 검증](/ai/ai-json-output-validation/)
