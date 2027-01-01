---
layout: single
lang: en
locale: en-US
title: "C++ vectorization and auto-vectorization: SIMD, alignment and measurement"
excerpt: "Understand SIMD and compiler vectorization, including a corrected AVX example with scalar tail."
description: "Understand SIMD and compiler vectorization, including a corrected AVX example with scalar tail."
permalink: /en/cpp/vectorization/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-14
last_modified_at: 2027-01-01
---

## What is vectorization?

SIMD (Single Instruction, Multiple Data) operations process several data elements within one vector instruction. A vectorized loop loads groups of elements into registers, applies a vector operation, and stores results. It can improve throughput in repeated arithmetic when memory bandwidth, dependencies and other overheads permit.

## Benefits and limits

Advantages are higher arithmetic throughput and more concise vector operations. Limitations include implementation complexity, memory alignment, data dependencies and portability. Loop-carried dependencies such as a[i]=a[i−1]+b[i] can prevent straightforward SIMD. Branches may need mask/select operations; difficult-to-analyze function calls can inhibit vectorization.

Data should be laid out contiguously when practical. Some aligned instructions require addresses aligned to 16 or 32 bytes. alignas or properly aligned allocation is appropriate when using those instructions; modern hardware also supports unaligned loads, and data alignment is not always a mandatory condition. Use CPU-supported ISA features; SSE, AVX, AVX2 and AVX-512 are different feature sets. Intrinsics reduce portability across architectures.

## Auto-vectorization

Optimizing compilers analyze loops, dependencies, aliasing, bounds and operation types to generate SIMD instructions without explicit intrinsics. A simple counted loop over contiguous independent data is a good candidate. Optimization level and compiler/version settings affect results, and not all loops can be transformed.

Use GCC reports such as -fopt-info-vec or MSVC /Qvec-report to inspect vectorization rather than assuming it happened. Compiler optimization flags such as -O2 or -O3 commonly enable relevant passes. -ffast-math can permit transformations that change floating-point behavior; do not enable it merely for speed when numerical semantics matter.

## Corrected AVX example

```cpp
#include <iostream>
#include <cstddef>
#include <immintrin.h>

// Requires AVX support at runtime; compile with -mavx or an equivalent target.
void add_arrays(const float* a, const float* b, float* c, std::size_t n) {
    std::size_t i = 0;
    for (; n - i >= 8; i += 8) {
        __m256 va = _mm256_loadu_ps(a + i);
        __m256 vb = _mm256_loadu_ps(b + i);
        _mm256_storeu_ps(c + i, _mm256_add_ps(va, vb));
    }
    for (; i < n; ++i) c[i] = a[i] + b[i];
}

void add_scalar(const float* a, const float* b, float* c, std::size_t n) {
    for (std::size_t i = 0; i < n; ++i) c[i] = a[i] + b[i];
}

int main() {
    float a[9] = {1,2,3,4,5,6,7,8,9};
    float b[9] = {9,10,11,12,13,14,15,16,17};
    float c[9]{};
    add_arrays(a,b,c,9);
    for (float x : c) std::cout << x << ' ';
    std::cout << '\n';
}
```

The original used aligned AVX loads on ordinary stack arrays without explicit alignment and assumed n divisible by eight. This example uses unaligned loads/stores and a scalar remainder loop. The floating-point addition instructions require AVX, not specifically AVX2. On a compatible x86 machine, compile with g++ -O3 -mavx main.cpp -o app. Expected output: 10 12 14 16 18 20 22 24 26.

Do not execute the AVX branch on a CPU or OS that lacks AVX support. A portable production program should choose a supported implementation at runtime or deployment time and keep a scalar fallback.

## Verification and benchmark

Compare output to add_scalar on zero, small, odd and large sizes. Use distinct arrays and valid bounds (if aliasing is supported, define its contract). Repeat with realistic data sizes, warm and cold caches, measure throughput, and inspect compiler reports or assembly. SIMD speedup is not guaranteed when memory bandwidth is the limiting resource. Debug against the scalar reference first.
