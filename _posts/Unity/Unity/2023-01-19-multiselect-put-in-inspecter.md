---
title:  "[Unity] 유니티 여러개 오브젝트 또는 데이터를 인스펙터에 동시에 넣기"
excerpt: put multi select object in inspecter

categories:
  - Unity
tags:
  - [Unity, multi select, one time, 유니티, 여러개 동시게 넣기]

toc: true
toc_sticky: true
 
date: 2023-01-19
last_modified_at: 2027-01-02
---

## 개요

유용한 기능중 한가지 입니다. 코드 인스펙터에서 배열 형태로 오브젝트 또는 sprite등의 데이터 등을 지정할때 일일히 배열에 넣는것이 매우 비효율적이기에 사용하는 방법입니다.
새로운 방법이나 신기술이 아닌 기존의 기술이지만 모르시거나 사용해본적이 없었던 방식일 수도 있기 때문에 이런 방법도 있으니 실무나 학습때 유용할것이라 판단됩니다.

---
## 방법
---

많은 분들이 아래와 같이 복수의 sprite나 gameObject, Prefab등을 배열 형식으로 지정, 인스펙터를 통해 스크립트와 연결할 수 있다는것을 알고 계실 것 입니다.

```C#
#region private
[SerializeField] Sprite[] _sprites;
```

상기와 같이 Sprite[]형식으로 할 경우 유니티의 인스펙터 상에서는 아래와 같이 표시가되어 복수의 오브젝트를 추가할 수 있게 됩니다. <br>

![Sprite 배열을 Inspector에서 선택하는 화면](https://user-images.githubusercontent.com/40765022/211181182-4bd616c8-1f2a-4a26-8395-9d7a0969032d.png)

<br>

여기서부터 중요한 부분인데 인스펙서 창의 오른쪽 상단을 보시면 아래와 같이 자물쇠 표시가 되어있습니다.
![Inspector 잠금 버튼 위치](https://user-images.githubusercontent.com/40765022/211181181-f930e08c-fbbc-4eb4-9e06-ced5a44785fb.png)

<br>

이 버튼은 현재 보고 있는 인스펙터 창을 고정하여 다른 오브젝트나 project내 다른것을 선택하더라도 선택한 것의 정보가 아닌 고정된 인스펙터 창을 보여주는 역할을 합니다. <br>

<video width="70%" height="70%" controls="controls">
  <source src="/assets/images/post/Unity/Unity/multi_select_00.mp4" type="video/mp4">
</video>

<br><br>
이제 제가 다음엔 어떻게 하는지 짐작 되시는 분들도 계실겁니다. <br>
다음 동영상과 같이 여러 오브젝트를 넣고자 하는 오브젝트의 인스펙터 창을 고정한 후, <br>
넣어줄 복수의 오브젝트를 선택하여 한번에 드래그 앤 드롭으로 넣어주기만 하면 됩니다. <br>

<video width="70%" height="70%" controls="controls">
  <source src="/assets/images/post/Unity/Unity/multi_select_01.mp4" type="video/mp4">
</video>

## 실습 코드: 배열에 할당된 Sprite 활용하기

```csharp
using UnityEngine;
using UnityEngine.UI;

public class IconPicker : MonoBehaviour
{
    [SerializeField] private Sprite[] sprites;
    [SerializeField] private Image preview;

    public void Select(int index)
    {
        if (preview == null || sprites == null ||
            index < 0 || index >= sprites.Length)
            return;

        preview.sprite = sprites[index];
        preview.enabled = preview.sprite != null;
    }

    private void Start() => Select(0);
}
```

Canvas의 Image를 Preview 필드로 지정하고 Project 창의 Sprite 세 개를 선택해 잠긴 Inspector의 Sprites 배열 헤더에 드래그합니다. Play Mode에서 첫 이미지가 표시되는지 확인하고 버튼 이벤트를 Select(1), Select(2)에 연결해 변경되는지 확인합니다.

## 실무 사례와 확인 사항

아이템 데이터, 프리셋, 적 캐릭터 Prefab 목록을 한 번에 연결할 때 유용합니다. 다만 드래그한 순서가 게임 데이터의 고유 ID를 대신할 수는 없습니다. 배열을 재정렬하면 저장된 숫자 인덱스가 다른 Sprite를 가리킬 수 있습니다. 오래 유지해야 하는 게임 데이터는 고유 ID 또는 ScriptableObject 참조를 검토합니다.

에디터 버전과 Inspector 상태에 따라 여러 항목을 배열에 추가하는 동작이 달라질 수 있습니다. 작업 전에 배열의 기존 값, 드래그 후 실제 개수와 순서를 확인하고 씬 또는 Prefab을 저장합니다. Inspector 잠금을 풀지 않아 원하는 오브젝트가 표시되지 않는 경우도 있으므로 연결을 마치면 잠금을 해제합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
