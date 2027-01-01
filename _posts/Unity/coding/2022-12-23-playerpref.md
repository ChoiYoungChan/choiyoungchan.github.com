---
title:  "[Unity] 유니티 PlayerPref를 이용해 데이터 저장 및 사용하는 방법"
excerpt: playerpref in Unity

categories:
  - Unity Code
tags:
  - [Unity, 유니티, PlayerPref]

toc: true
toc_sticky: true
 
date: 2022-12-23
last_modified_at: 2027-01-01
---

## PlayerPrefs는 어떤 데이터에 적합한가?

Unity PlayerPrefs는 앱이 닫혀도 남겨 둘 간단한 로컬 설정을 저장하는 API입니다. int, float, string 세 가지 타입을 키로 관리합니다. 예를 들어 음악 볼륨, 마지막 선택한 언어, 튜토리얼 완료 여부에는 적합합니다. 그러나 암호화되지 않은 로컬 저장소이므로 비밀번호, 결제 토큰이나 서버가 신뢰해야 하는 게임 재화에 사용해서는 안 됩니다.

## 저장·로드를 하나의 컴포넌트로 구현

```csharp
using UnityEngine;

public class AudioPreferences : MonoBehaviour
{
    private const string VolumeKey = "settings.music.volume.v1";

    void Start()
    {
        float volume = Mathf.Clamp01(
            PlayerPrefs.GetFloat(VolumeKey, 0.8f));
        AudioListener.volume = volume;
    }

    public void SetVolume(float value)
    {
        value = Mathf.Clamp01(value);
        AudioListener.volume = value;
        PlayerPrefs.SetFloat(VolumeKey, value);
    }

    public void CommitSettings()
    {
        PlayerPrefs.Save();
    }

    public void ResetVolume()
    {
        PlayerPrefs.DeleteKey(VolumeKey);
        AudioListener.volume = 0.8f;
        PlayerPrefs.Save();
    }
}
```

슬라이더 변경 이벤트에 SetVolume을 연결하고 설정 창을 닫을 때 CommitSettings를 호출합니다. 처음 실행하면 기본값 0.8, 0.3으로 변경 후 저장하고 재실행하면 0.3이 적용되는지 확인합니다. 저장 빈도가 너무 높으면 I/O 지연이 발생할 수 있으므로 슬라이더 움직임마다 Save를 호출하지 않습니다.

## 다른 타입과 데이터 초기화

```csharp
PlayerPrefs.SetInt("tutorial.done", 1);
PlayerPrefs.SetString("settings.language", "ko");
bool seen = PlayerPrefs.GetInt("tutorial.done", 0) != 0;
string language = PlayerPrefs.GetString("settings.language", "en");
```

키가 존재하는지는 HasKey로 확인합니다. DeleteAll은 현재 애플리케이션의 전체 PlayerPrefs를 삭제하므로 특정 설정을 초기화할 때는 DeleteKey가 적합합니다. 기존 Unity 2021.3 에디터에서는 아래와 같이 전체 초기화 메뉴를 이용할 수도 있었으며 버전에 따라 표시가 다를 수 있습니다.

![Unity 에디터 PlayerPrefs 초기화 메뉴 예시](https://user-images.githubusercontent.com/40765022/209464806-acec0f19-3f76-4d93-8d63-dfd052b5d26d.png)

## 저장 형식의 선택

복잡한 인벤토리·스테이지 기록은 구조화된 JSON 파일 또는 데이터베이스가 더 유용할 수 있습니다. 온라인 게임의 유료 재화는 서버를 신뢰 원천으로 사용합니다. 실제 운영에서 앱 종료, 강제 종료, 앱 업데이트, 저장 키 변경 및 기존 값 없는 경우를 테스트합니다.

참고: [Unity PlayerPrefs 공식 문서](https://docs.unity3d.com/kr/2021.3/ScriptReference/PlayerPrefs.html).

[Top](#){: .btn .btn--primary }{: .align-right}
