---
title:  "[Unity] 유니티 스크립트에서 문자열 줄바꾸기"
excerpt: Wrap string in script

categories:
  - Unity
tags:
  - [Unity, 문자열 줄바꿈, Script, Wrap string in script , 스크립트]

toc: true
toc_sticky: true
 
date: 2022-12-12
last_modified_at: 2027-01-01
---

## 줄바꿈이 제대로 표시되지 않는 이유

Unity의 C# 문자열에서도 일반적인 줄바꿈 문자 `\n`은 정상 작동합니다. 문제는 Inspector 또는 외부 JSON에서 입력한 역슬래시와 n이 실제 개행 문자가 아닐 때입니다. 예를 들어 C# 코드의 `"첫 줄\n두 번째 줄"`은 개행 문자를 포함하지만 `@"첫 줄\n두 번째 줄"`은 역슬래시를 문자 그대로 저장합니다. Text가 개행을 포함하더라도 RectTransform의 높이나 Vertical Overflow 설정에 따라 두 번째 줄이 가려질 수 있습니다.

## 방법 1. Inspector에서 여러 줄 입력하기

```csharp
using UnityEngine;
using UnityEngine.UI;

public class MessagePanel : MonoBehaviour
{
    [SerializeField] private Text label;
    [SerializeField, TextArea(2, 5)] private string message;

    private void Start()
    {
        if (label != null) label.text = message;
    }
}
```

Canvas 아래 Legacy Text를 생성하고 스크립트를 GameObject에 붙입니다. Inspector의 Label에 Text를 연결한 후 Message 필드에서 Enter를 눌러 여러 줄을 입력합니다. `TextArea`는 편집 화면에 영향을 주는 특성이지 런타임에 문자열을 자동 변환하는 기능은 아닙니다.

![Inspector에서 여러 줄 문자열을 직접 입력한 예](https://user-images.githubusercontent.com/40765022/207053534-bc1d5f65-1b2a-4ab9-8313-1c18ae703242.png)

## 방법 2. 코드에서 줄바꿈 만들기

```csharp
label.text = "앞\n뒤";
label.text = string.Join("\n", new[] { "퀘스트 완료", "보상: 100G" });
label.text = "앞" + System.Environment.NewLine + "뒤";
```

위 코드는 각각 두 줄을 표시합니다. 플랫폼별 개행이 필요한 텍스트 파일에는 Environment.NewLine이 유용하지만 Unity UI의 경우 LF 하나로도 충분합니다.

![개행 후 위아래 두 줄로 표시된 Unity UI](https://user-images.githubusercontent.com/40765022/207053536-60d55666-f0dd-4f0b-b81e-b22b54244e41.png)

## 실무 예시: 외부 데이터에서 개행 처리

CSV나 서버의 응답에서 역슬래시 문자가 그대로 들어왔다면, 해당 데이터 포맷에서 이 문자를 개행으로 사용하기로 정의한 경우에만 `message.Replace("\\n", "\n")`을 적용합니다. JSON은 정상적인 파서가 이스케이프를 해석하므로 무조건 치환하면 사용자가 입력한 문자열이 손상될 수 있습니다.

텍스트가 보이지 않는다면 ① 실제 개행인지 ② Text의 너비·높이 및 overflow ③ 부모 레이아웃 그룹 ④ 폰트 크기 순으로 확인합니다. TextMeshPro를 사용할 때는 필드 타입을 TMP_Text로 교체할 수 있으며 문자열 조작 자체는 동일합니다. 에디터 검증 시 두 줄뿐 아니라 긴 한국어 문장, 빈 줄, 모바일 화면 회전도 확인하는 것이 좋습니다.

[Top](#){: .btn .btn--primary }{: .align-right}
