---
title:  "[Unity] 유니티 텍스트 크기 자동조정 하는 방법에 관하여"
excerpt: Unity text size bestfit

categories:
  - Unity
tags:
  - [Unity, text size bestfit, 텍스트 크기 자동조정, 유니티]

toc: true
toc_sticky: true
 
date: 2023-11-20
last_modified_at: 2027-01-01
---

## 텍스트 자동 크기 조절이 필요한 이유

같은 UI라도 휴대폰 화면 비율, 한국어·영어 번역 길이, 사용자 글꼴 설정에 따라 표시 공간이 부족할 수 있습니다. Unity의 Legacy Text 컴포넌트의 Best Fit은 지정된 RectTransform 안에서 최소 및 최대 크기 범위를 바탕으로 글자 크기를 선택합니다. 모든 텍스트를 무한정 줄여 넣는 기능은 아니며 지정된 최소 크기, 줄바꿈과 overflow 설정 등의 영향을 받습니다.

## Inspector 설정

Text 컴포넌트에서 Best Fit을 켠 후 Min Size와 Max Size를 설정합니다.

![Text의 Best Fit 설정 예시](https://github.com/user-attachments/assets/5fa5a895-16ea-4412-8e46-cd24ece41e43)

기존 시연:

<video width="70%" controls="controls"><source src="/assets/images/post/Unity/Unity/bestfit_01.mp4" type="video/mp4"></video>

## 코드로 설정하기

```csharp
using UnityEngine;
using UnityEngine.UI;

public class AutoFitTitle : MonoBehaviour
{
    [SerializeField] private Text titleText;
    void Start()
    {
        if (titleText == null) return;
        titleText.resizeTextForBestFit = true;
        titleText.resizeTextMinSize = 18;
        titleText.resizeTextMaxSize = 32;
        titleText.text = "스테이지 12: 오래된 성의 비밀";
    }
}
```

한 줄의 버튼에 18~32 크기를 지정한 경우 짧은 라벨은 크게, 긴 라벨은 더 작게 표시될 수 있습니다. 실제 최소 크기는 디자인 및 접근성 목표로 정하십시오. TextMeshPro에서는 Auto Size라는 별도 기능과 min/max 크기를 사용합니다.

## 실무: 다국어 버튼과 본문 UI의 차이

단일 버튼처럼 공간이 제한된 UI는 크기 조절이 유용합니다. 하지만 본문, 약관, 긴 퀘스트 설명은 축소보다 줄바꿈과 스크롤이 읽기 편합니다. 화면 320픽셀 폭에서 긴 영어와 일본어·한국어 문장을 테스트하고, 최대 숫자와 줄바꿈도 비교합니다. UI가 지속적으로 갱신되는 카운터에서 크기 재계산이 반복되면 UI 리빌드 비용이 생길 수 있습니다. 값이 변경될 때만 업데이트하고 실제 기기의 Profiler에서 측정합니다.

| 상황 | 권장 처리 |
| --- | --- |
| 짧은 라벨 | 고정 크기 |
| 번역 때문에 길이가 달라지는 버튼 | 최소/최대 지정 Auto Size |
| 긴 설명 | 줄바꿈과 스크롤 |
| 잘려서는 안 되는 필수 메시지 | 컨테이너 확장 또는 새 레이아웃 |

[Top](#){: .btn .btn--primary }{: .align-right}
