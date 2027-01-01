---
title:  "[Unity] Unity에서 랜덤(Random) 좌표에 생성(Instantiate) 및 좌표 이동"
excerpt: GameObject Random Instantiate in Unity

categories:
  - Unity Code
tags:
  - [Unity, Random Pos, 랜덤 생성, 랜덤 좌표]

toc: true
toc_sticky: true
 
date: 2022-04-16
last_modified_at: 2027-01-02
---

## *개요*
게임 개발에서 랜덤 좌표에 게임오브젝트를 생성해야될 때가 있습니다.(몬스터, 보스의 범위공격 등등)
기초적인 부분이지만 한번 짚고 가도록 하겠습니다.

---
## *순서*
1. 생성할 영역을 지정
2. 좌표를 랜덤으로 지정
3. 지정한 랜덤 좌표에 오브젝트를 생성(이미 생성되있는 오브젝트에 랜덤 좌표 입력)
 
---
### *예제*

---
BoxCollider를 스폰 범위로 지정하고 버튼으로 생성·재배치·초기화하는 구조를 아래의 개선된 전체 코드로 구현합니다.

## 개선된 전체 예제: 로컬 영역을 월드 좌표로 변환

BoxCollider.size와 center는 로컬 공간이다. 임의로 -20~20을 더하면 콜라이더 바깥으로 나갈 수 있고, 회전 및 스케일도 반영되지 않는다. 아래는 영역 안에 오브젝트 중심점을 균일하게 뽑고 기존 인스턴스는 재배치한다. 스폰 개수가 바뀌어도 리스트 길이에 맞춰 조절한다.

![회전된 BoxCollider 안에서 균일 표본](/assets/images/editorial/coding-unity-random-pos-deep-dive.svg)

*local center ± size/2 → TransformPoint → world position*

~~~csharp
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class AreaSpawner : MonoBehaviour {
    [SerializeField] GameObject prefab;
    [SerializeField] BoxCollider area;
    [SerializeField] Button randomButton, resetButton;
    [SerializeField, Min(0)] int count=10;
    readonly List<GameObject> objects=new List<GameObject>();
    void OnEnable() {
        randomButton.onClick.AddListener(Spawn);
        resetButton.onClick.AddListener(Clear);
    }
    void OnDisable() {
        randomButton.onClick.RemoveListener(Spawn);
        resetButton.onClick.RemoveListener(Clear);
    }
    Vector3 Sample() {
        Vector3 h=area.size*.5f;
        Vector3 local=area.center+new Vector3(
            Random.Range(-h.x,h.x),Random.Range(-h.y,h.y),
            Random.Range(-h.z,h.z));
        return area.transform.TransformPoint(local);
    }
    public void Spawn() {
        objects.RemoveAll(x=>!x);
        while(objects.Count>count && objects.Count>0) {
            int i=objects.Count-1;
            Destroy(objects[i]);objects.RemoveAt(i);
        }
        for(int i=0;i<count;i++) {
            Vector3 pos=Sample();
            if(i<objects.Count) objects[i].transform.position=pos;
            else objects.Add(Instantiate(prefab,pos,Quaternion.identity));
        }
    }
    public void Clear() {
        foreach(var obj in objects) if(obj) Destroy(obj);
        objects.Clear();
    }
    void OnDestroy(){Clear();}
}
~~~

Inspector에 prefab, area, 두 버튼을 연결한다. 테스트: BoxCollider를 이동하고 Y축 45° 회전·비균일 스케일을 준 뒤, 생성된 중심점을 InverseTransformPoint로 돌려 각 축 범위 내에 있는지 검사한다. 오브젝트 전체가 내부에 들어가야 하면 실제 콜라이더 반경만큼 안전 여백을 주며, 바닥/장애물·겹침 조건은 별도로 검사한다. 대량 생성은 객체 풀링을 활용한다. 기존 실행 영상은 원래 실험의 화면이다.

#### **실행 영상** <br>
<video width="70%" height="70%" controls="controls">
  <source src="/assets/images/post/Unity/Unity/random_pos_005.mp4" type="video/mp4">
</video>

 <br> <br>

**[초기화버튼 추가]** <br>
<video width="70%" height="70%" controls="controls">
  <source src="/assets/images/post/Unity/Unity/random_pos_006.mp4" type="video/mp4">
</video>




<br>

