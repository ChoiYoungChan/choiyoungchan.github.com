---
title:  "[Unity] 머테리얼이나 오브젝트가 분홍색으로 깨질때 대응하는 방법"
excerpt: Responding to Material Cracking Error just like pink

categories:
  - Unity Error Respond
tags:
  - [Unity, 유니티, 머테리얼, 깨짐, 분홍색, Material, Cracking, pink]

toc: true
toc_sticky: true
 
date: 2023-02-17
last_modified_at: 2027-01-02
---

## 분홍색 오브젝트는 렌더러가 셰이더를 정상 사용할 수 없는 신호입니다

Unity에서 자홍색(분홍색) 오브젝트가 보이는 경우 셰이더 컴파일 실패, 누락된 셰이더 또는 현재 렌더 파이프라인과 맞지 않는 셰이더일 가능성이 큽니다. 실제 텍스처의 색상 문제와 다릅니다. 프로젝트 전체가 변했는지 개별 머티리얼만 문제인지 먼저 확인합니다.

![렌더 파이프라인·셰이더 오류의 점검 흐름](/assets/images/editorial/unity-magenta-shader-check.svg)

### 기존 오류 사례 화면

![전체 오브젝트의 분홍색 표시 예시](https://github.com/user-attachments/assets/71f6ea93-60b8-4151-bad0-31a0814e03d2)

![머티리얼이 분홍색으로 렌더링된 예시](https://github.com/user-attachments/assets/27609eff-6927-4b30-8981-3b2ed5eb7331)

## 1. Console에서 실제 원인 확인

Console의 첫 shader compile 에러를 확인합니다. 에러 메시지의 shader 이름, 플랫폼, pass, 사용 불가능한 include 등을 기록합니다. 렌더 파이프라인 설정인 Project Settings의 Graphics와 Quality에서 실제 사용하는 Render Pipeline Asset이 일치하는지 확인합니다. URP 프로젝트에서 Built-in Standard 셰이더를 사용했다면 URP/Lit 등 호환 셰이더가 필요할 수 있습니다.

## 2. 변경 범위를 줄여 수정합니다

현재 Unity 공식 문서에서는 Window > Rendering > Render Pipeline Converter에서 Built-in to URP 및 Material Upgrade를 선택하는 경로를 안내합니다. Unity 및 URP 패키지 버전에 맞는 메뉴를 사용하고, 한 개의 머티리얼을 복제해 색상·텍스처가 유지되는지 확인합니다. 아래 기존 화면의 메뉴 명칭은 당시 Unity 버전에서 보이는 예시이며 최신 버전에서는 달라질 수 있습니다.

![기존 URP 머티리얼 업그레이드 메뉴](https://github.com/user-attachments/assets/adbbcdb5-03cd-4f71-9013-5311807b9de7)

임포트 문제로 의심되면 해당 셰이더 또는 에셋만 Reimport를 먼저 시도합니다.

![기존 Reimport 메뉴](https://github.com/user-attachments/assets/1cde58a3-fa46-4ba0-b829-e9f30c79033a)

텍스처 또는 파라미터를 바꿔서 해결되기도 하지만 이는 근본 원인이 확인된 것과는 별개입니다.

![기존 머티리얼 설정 화면](https://github.com/user-attachments/assets/d39a899c-b7ac-4f6e-b816-5509c020a049)

## 3. 현재 문제 머티리얼 로그 출력

~~~csharp
using UnityEngine;
public sealed class ShaderCheck : MonoBehaviour
{
    [SerializeField] private Renderer target;
    private void Start()
    {
        if (!target) return;
        foreach (Material material in target.sharedMaterials)
        {
            if (!material || !material.shader) {
                Debug.LogWarning("Missing material or shader", target);
                continue;
            }
            Debug.Log($"{material.name}: {material.shader.name}, supported={material.shader.isSupported}");
        }
    }
}
~~~

Renderer를 Inspector에서 연결한 뒤 실제 Console 로그와 프로젝트의 파이프라인을 비교하세요. isSupported가 true라도 색상·기능이 정확하거나 모든 pass가 의도대로 렌더링된다는 의미는 아닙니다. 플레이 모드뿐 아니라 실제 대상 플랫폼 빌드에서 확인합니다. 프로젝트 전체 에셋을 일괄 업그레이드하기 전에는 변경 사항을 VCS에 보존하세요.

[Unity 공식 머티리얼 업그레이드 문서](https://docs.unity3d.com/kr/current/Manual/upgrade-material.html) · [Render Pipeline Converter](https://docs.unity3d.com/kr/current/Manual/urp/features/rp-converter.html)

[Top](#){: .btn .btn--primary }{: .align-right}
