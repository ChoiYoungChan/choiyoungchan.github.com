---
title:  "[Unity] 유니티 자동으로 이미지 크기(size) 조정하기"
excerpt: Unity Set Native Size

categories:
  - Unity
tags:
  - [Unity, Set Native Size, 네이티브사이즈, Script, 자동 크기조절, 스크립트]

toc: true
toc_sticky: true
 
date: 2022-12-11
last_modified_at: 2027-01-01
---

## Set Native Size가 하는 일

Unity UI Image의 SetNativeSize를 호출하면 Sprite의 크기 및 Pixels Per Unit 설정에 기반하여 RectTransform 크기를 맞춥니다. 텍스처 자체를 리사이즈하거나 이미지 파일을 수정하는 작업은 아닙니다. Canvas Scaler와 부모 레이아웃에 따라 최종 화면의 픽셀 크기는 달라질 수 있습니다.

## Inspector에서 설정하는 방법

1. Canvas 아래 Image를 만들고 Source Image에 Sprite를 지정합니다.

![Image 컴포넌트의 Sprite 지정 화면](https://user-images.githubusercontent.com/40765022/206886182-273403ab-7ede-40e4-a6a9-b68aca3574db.png)

2. Preserve Aspect 부근의 Set Native Size 버튼을 누릅니다.

![Inspector의 Set Native Size 버튼](https://user-images.githubusercontent.com/40765022/206886184-acfebbed-c42e-4281-b53b-87f886239b0a.png)

3. RectTransform 크기가 변경되는지 확인합니다.

![Native Size 적용 후 이미지 크기 변경 결과](https://user-images.githubusercontent.com/40765022/206886186-ba7f8c16-1edc-4b48-a22b-e6dd377d60ad.png)

## 스크립트에서 이미지 변경과 함께 적용

```csharp
using UnityEngine;
using UnityEngine.UI;

public class IconView : MonoBehaviour
{
    [SerializeField] private Image icon;
    [SerializeField] private Sprite initialSprite;

    void Start() => Show(initialSprite);

    public void Show(Sprite sprite)
    {
        if (icon == null) return;
        icon.sprite = sprite;
        icon.enabled = sprite != null;
        if (sprite != null) icon.SetNativeSize();
    }
}
```

서로 크기가 다른 아이콘을 지정하고 Show를 호출하면 지정된 Sprite의 기본 비율을 바탕으로 이미지 크기가 갱신됩니다. Sprite가 null일 때는 이미지를 숨기며 잘못된 참조를 방지합니다.

## 실무에서는 언제 사용하나?

장비 설명, 원본 해상도의 UI 아이콘 검수, 픽셀 아트 미리보기 등에 적합합니다. 반면 모든 아이템이 동일한 64×64 슬롯에 들어가야 한다면 SetNativeSize가 오히려 그리드를 깨뜨릴 수 있습니다. 그런 경우 크기를 고정하고 Preserve Aspect 또는 AspectRatioFitter로 비율을 관리합니다. ContentSizeFitter나 LayoutGroup이 직접 크기를 결정하는 경우 SetNativeSize 결과를 다음 레이아웃 계산이 덮어쓸 수도 있으므로 부모 설정을 확인합니다.

참고: [Unity Image.SetNativeSize](https://docs.unity3d.com/2018.4/Documentation/ScriptReference/UI.Image.SetNativeSize.html).

[Top](#){: .btn .btn--primary }{: .align-right}
