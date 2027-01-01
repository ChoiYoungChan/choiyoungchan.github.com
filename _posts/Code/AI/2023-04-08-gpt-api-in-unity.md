---
title: "[Unity] 유니티에서 GPT API 활용하기"
excerpt: 유니티에서 Gpt Api사용하기

categories:
  - AI
tags:
  - [Unity, AI, GPT, 유니티]

toc: true
toc_sticky: true
 
date: 2023-04-08
last_modified_at: 2027-01-02
---
## Unity에서 생성형 AI를 연결하는 구조 (2027년 개정)

NavMesh는 경로 탐색을 위한 기술이고 생성형 언어 모델은 사용자의 자연어 요청에 응답하는 도구다. 서로 대체 관계가 아니다. [Unity NavMesh 글](https://choiyoungchan.github.io/unity/navmesh/), [기존 GPT3.5 Unity 실험 저장소](https://github.com/ChoiYoungChan/Unity_GPT3.5inUnity). 기존 실험은 2023년의 직접 API 연결 방식이며 오늘날 배포 가능한 구조로 사용하지 않는다.

### 1. 백엔드에서 프로젝트 키와 모델 설정

[OpenAI API 키 관리](https://platform.openai.com/api-keys)에서 프로젝트 키를 준비하고 서버에서만 환경 변수 또는 비밀 저장소에 둔다. ChatGPT 구독과 개발자 API의 사용료는 별도로 관리한다. 이 글은 실제 결제나 API 호출을 수행하지 않는다.

Unity 클라이언트는 자신의 애플리케이션 서버에 질문을 보낸다. 서버에서 인증과 요청 검증 후 Responses API에 연결하고 결과 텍스트만 반환한다. URL, 입력 및 응답 스키마는 서버에서 관리한다. 응답은 항상 성공한다고 가정하지 않는다.

### 2. Unity의 요청 및 응답 DTO

Unity JsonUtility는 직렬화 가능한 필드를 사용한다. 서버 응답을 {"text":"..."} 형태로 약속하고, 실패 시 HTTP 상태와 오류 처리 로직을 분리한다. 다음은 Unity 2022.3 이상에서 자체 백엔드에 요청을 보내는 코루틴이다. HTTPS 주소는 자신의 서비스로 교체하고 session은 로그인에서 얻은 사용자 토큰을 전달한다.

~~~csharp
using System;
using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

public class AiChat : MonoBehaviour {
    [Serializable] class Req { public string question; }
    [Serializable] class Reply { public string text; }
    [SerializeField] string endpoint = "https://example.invalid/chat";
    public IEnumerator Ask(string question,string session,Action<string> onAnswer) {
        if(string.IsNullOrWhiteSpace(question)) yield break;
        var json = JsonUtility.ToJson(new Req { question=question });
        using(var request = new UnityWebRequest(endpoint,"POST")) {
            request.uploadHandler = new UploadHandlerRaw(Encoding.UTF8.GetBytes(json));
            request.downloadHandler = new DownloadHandlerBuffer();
            request.SetRequestHeader("Content-Type","application/json");
            request.SetRequestHeader("Authorization","Bearer "+session);
            request.timeout = 20;
            yield return request.SendWebRequest();
            if(request.result != UnityWebRequest.Result.Success) {
                Debug.LogWarning("Chat request failed: "+request.responseCode);
                yield break;
            }
            Reply reply=null;
            try { reply=JsonUtility.FromJson<Reply>(request.downloadHandler.text); }
            catch(ArgumentException) { Debug.LogWarning("Invalid response"); }
            if(reply!=null && !string.IsNullOrWhiteSpace(reply.text))
                onAnswer?.Invoke(reply.text);
        }
    }
}
~~~

입력 UI에서는 요청 중 버튼을 비활성화하고 정상·실패·취소 모든 경로에서 복구한다. 실제 앱에서는 코루틴 중단과 화면 전환 시 요청 취소 및 결과 표시의 생명주기를 관리한다. 이 코드의 endpoint는 예시이며 백엔드가 준비되기 전에는 호출할 수 없다. 서버는 사용자 인증 토큰 검증을 우선 수행해야 한다.

### 3. 기존 실험 영상

아래 영상은 원래 레거시 프로젝트의 결과이며 최신 API나 서버 인증을 검증한 화면이 아니다.

<video width="70%" height="70%" controls="controls">
  <source src="/assets/images/post/Algorithm/AI/gpt_api_000.mp4" type="video/mp4">
</video>

## 서버 측 API 연결과 테스트 방법

OpenAI API 키는 빌드 파일에서 추출될 수 있으므로 Unity의 const, ScriptableObject, PlayerPrefs 또는 클라이언트 환경 변수에 넣지 않는다. 클라이언트에는 자체 서비스 세션 토큰만 전달한다. 서버에서 요청 길이·인증·사용량을 검증하고 모델 ID 및 비밀값을 환경 변수로 설정한다. 아래는 실제 네트워크 없이 서버 어댑터를 독립적으로 시험할 수 있는 Python 예제다.

![게임 클라이언트와 모델 API 서버의 경계](/assets/images/editorial/ai-gpt-api-in-unity-deep-dive.svg)

*Unity: 사용자 세션 → Backend: 권한·비용 제한 → OpenAI API*

~~~python
from types import SimpleNamespace
def answer(client, model, question):
    if not isinstance(question, str) or not 1 <= len(question.strip()) <= 500:
        raise ValueError("invalid question")
    response = client.responses.create(
        model=model, input=question, max_output_tokens=300)
    text = response.output_text
    if not text:
        raise RuntimeError("no text response")
    return {"text": text}

class FakeResponses:
    def create(self, **kwargs):
        assert kwargs["max_output_tokens"] == 300
        return SimpleNamespace(output_text="Hello adventurer")
fake = SimpleNamespace(responses=FakeResponses())
assert answer(fake, "test-model", "Hello") == {"text": "Hello adventurer"}
try:
    answer(fake, "test-model", "")
except ValueError:
    print("empty rejected")
print("mock response verified")
~~~

서버의 실제 호출에서는 OpenAI Python SDK를 설치하고 OpenAI()와 os.environ["OPENAI_MODEL"]을 answer에 주입한다. 모델 접근 권한은 실제 프로젝트에서 확인한다. 위 예시는 가짜 응답만 사용하며 과금되지 않는다. 세션 인증 없이 공개 프록시로 운영하면 제3자가 비용을 발생시킬 수 있으므로 인증·요청 수/동시성 제한·timeout·출력 검증·사용량 기록을 배포 전 연결한다. [API 인증](https://developers.openai.com/api/reference/overview), [Responses 텍스트 생성](https://developers.openai.com/api/docs/guides/text).
