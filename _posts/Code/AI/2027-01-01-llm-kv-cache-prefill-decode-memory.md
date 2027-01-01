---
title: "[AI/LLM] KV Cache 메모리 계산: Prefill과 Decode 단계의 추론 비용"
excerpt: "자기회귀 Transformer의 K/V 재사용, 레이어별 cache 크기와 grouped-query attention, 측정 기준을 정리합니다."
categories:
  - AI
tags:
  - LLM
  - KV Cache
  - Transformer
  - Inference
  - Memory
toc: true
toc_sticky: true
date: 2027-01-01 01:01:13 +0900
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /ai/llm-kv-cache-prefill-decode-memory/
---

## 생성할 토큰이 늘어날수록 GPU 메모리가 왜 증가하는가?

자기회귀 언어 모델은 이미 읽은 토큰을 바탕으로 새 토큰 하나를 생성한다. 매번 입력 시퀀스 전체를 다시 처리하면 앞 토큰의 attention K와 V를 반복 계산하게 된다. KV cache는 이전 토큰에서 계산된 key와 value를 각 레이어에 보관하고 새로운 위치의 계산에 재사용하는 구조다.

초기 prompt를 처리하는 prefill과 이후 토큰을 생성하는 decode는 계산 특성이 다르다. Prefill에서는 여러 위치를 병렬로 처리할 수 있고 decode에서는 각 새 토큰이 이전 토큰에 의존한다.

## 1. Cache 메모리 근사

모델 레이어 수 L, 배치 B, 저장된 시퀀스 길이 S, KV head 개수 H_kv, head 차원 D, 원소당 바이트 수 b라면 저장되는 K 및 V의 이론적인 총 크기는 다음과 같다.

```text
M = 2 × L × B × S × H_kv × D × b bytes
```

2는 K와 V를 모두 저장하기 때문이다. Q head 수와 KV head 수가 다른 grouped-query attention(GQA) 모델에서는 실제 KV head 수를 사용해야 한다.

```python
def kv_cache_gib(layers, batch, seq, kv_heads, head_dim, bytes_per):
    return (2 * layers * batch * seq * kv_heads
            * head_dim * bytes_per) / 1024**3

# 가상 모델: 32 layers, FP16 cache, 4096 tokens
print(kv_cache_gib(32, 1, 4096, 8, 128, 2))
# 0.5 GiB
print(kv_cache_gib(32, 1, 4096, 32, 128, 2))
# 2.0 GiB
```

두 설정의 Q head 수가 같다고 가정하더라도 KV head 수는 cache 크기를 크게 바꿀 수 있다. 실제 메모리에는 모델 가중치, 임시 연산 공간, 메모리 정렬, 캐시 관리자 메타데이터 및 GPU allocator 오버헤드가 더해진다.

## 2. 계산량 비교

단순 attention의 prefill은 길이 S의 모든 토큰 쌍을 계산하므로 attention 계산량이 대략 O(S²D)에 비례한다. 새 토큰 하나의 query는 cache에 보관된 S개 key와 비교하므로 해당 레이어의 decode attention 계산량은 O(SD)이다. 이전 K,V를 다시 만드는 연산도 줄인다. 정확한 총 FLOPs는 feed-forward 및 projection과 모델 구조까지 고려해야 한다.

cache가 있다고 decode 비용이 시퀀스 길이와 무관해지는 것은 아니다. Attention 계산과 KV cache를 읽는 메모리 대역폭 비용이 컨텍스트 길이에 따라 증가할 수 있다.

## 3. 실제 비교 시나리오

- 동일한 모델, dtype, GPU 환경을 고정한다.
- prompt 길이 512, 2048, 4096에서 time-to-first-token(TTFT), decode tokens/s 및 peak memory를 각각 기록한다.
- 배치 크기 1과 여러 동시 요청을 비교한다.
- 생성 토큰 수를 동일하게 고정하고 조건마다 warm-up을 수행한다.

동일 prompt가 반복될 때 prefix caching으로 초기 계산을 재사용할 수 있는지 확인한다. 여러 사용자 사이 캐시를 공유하는 설계에서는 접근 권한 및 데이터 격리도 고려해야 한다.

## 4. 주의할 점

Cache 양자화, sliding-window attention, paged cache 등은 서로 다른 비용 절감 전략이다. 실제 토큰 보존 범위나 수치 정밀도를 변경하는 방식은 모델 품질에 영향을 줄 수 있기에 운영 요구에 맞는 검증이 필요하다.

GPU 메모리 추정은 단위 GiB와 GB를 구분한다. 컨텍스트 상한, 동시 요청, 생성 길이를 함께 고려하여 메모리 부족을 예방하고 실제 추론 서버에서 관측값을 대조한다.



![KV Cache 예산 — 128 KiB / token — 5120 tokens / 요청 — 8 요청 = 5 GiB](/assets/images/editorial/llm-kv-cache-prefill-decode-memory-deep-dive.svg)

*KV Cache 예산 개념도 (설명용).*

## 5. 동시 요청 예산으로부터 허용 컨텍스트 길이를 계산한다

32 레이어, 8 KV head, 128 head dim, FP16 cache에서는 토큰당 2×32×8×128×2=131,072 bytes = 128 KiB이다. 프롬프트 4096 토큰, 최대 생성 1024 토큰이라면 한 요청 0.625 GiB이며 8개가 동시에 최대 길이에 도달하면 이론상 5 GiB가 필요하다.

~~~python
def max_tokens(cache_budget_gib, layers, heads, dim, elem_bytes):
    return int(cache_budget_gib*1024**3)//(2*layers*heads*dim*elem_bytes)
budget=max_tokens(5,32,8,128,2)
assert budget==40960
assert budget//8==5120
print(budget)
~~~

이는 전체 cache에 실제 할당 가능한 5GiB라는 가정의 계산 예시다. GPU의 총 VRAM을 그대로 넣으면 가중치와 중간 활성값이 빠지므로 과대평가한다. paged cache는 블록 단위 반올림과 메타데이터가 추가되고, 길이가 서로 다른 요청의 합계 S_i가 정적 padding 전체 길이와 다를 수 있다.

## 6. 성능 실험의 기록 단위

| 조건 | 기록할 지표 |
| --- | --- |
| Prompt 512→4096 | TTFT, prefill peak memory |
| 같은 prompt에서 생성 128→1024 | Decode tokens/s, 총 latency |
| 동시 요청 1→8 | 각 요청 p95, 총 tokens/s, OOM |
| GQA/MHA 서로 다른 모델 | KV head 수·품질·모델 크기를 함께 표기 |

일반적으로 prefill은 많은 행렬 연산을 활용하고 decode는 매 단계 cache 접근을 반복한다. 다만 GPU·배치·커널 구현마다 병목은 달라지므로 항상 메모리 대역폭만 병목이라고 단정하지 않는다. 토큰 admission 제어로 최대 생성 길이까지 예산을 예약하면 동시 요청이 갑자기 메모리 한도를 초과하는 상황을 줄일 수 있으며, 예약은 실제 종료 시 반환한다.

## 참고 자료

- [Vaswani et al., Attention Is All You Need (2017)](https://arxiv.org/abs/1706.03762)
- [Ainslie et al., GQA: Training Generalized Multi-Query Transformer Models (2023)](https://arxiv.org/abs/2305.13245)
- [Kwon et al., Efficient Memory Management for LLM Serving with PagedAttention (2023)](https://arxiv.org/abs/2309.06180)
