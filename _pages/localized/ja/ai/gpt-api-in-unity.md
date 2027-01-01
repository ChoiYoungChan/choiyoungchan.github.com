---
layout: single
lang: ja
locale: ja-JP
title: "UnityでGPT APIを活用する：JSON通信と安全なバックエンド連携"
excerpt: "GPT APIキーをサーバー側に置き、正しいJSONモデルとUnityWebRequestでUnityから利用する方法です。"
description: "GPT APIキーをサーバー側に置き、正しいJSONモデルとUnityWebRequestでUnityから利用する方法です。"
permalink: /ja/ai/gpt-api-in-unity/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-04-08
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 概要

AI APIはUnityやUnreal Engineのチャットボット、アプリ、ゲームの対話体験で活用できます。従来のゲームAIにも経路探索の[Unity NavMesh](https://choiyoungchan.github.io/unity/navmesh/)等があり、言語モデルは文章対話や開発支援を追加できます。この記事は2023年公開の実験を更新し、配布用実行ファイルに秘密APIキーを入れない設計へ修正します。

元の実験リポジトリ：[Unity_GPT3.5inUnity](https://github.com/ChoiYoungChan/Unity_GPT3.5inUnity)。当時の実装であり、現在の本番認証や要求処理としてそのまま使用しないでください。

## 1. APIアカウントとキー

[OpenAI開発者プラットフォーム](https://platform.openai.com/api-keys)でAPIプロジェクトやキーを作成し、課金・使用量上限を確認します。API課金はChatGPT契約とは別です。キーはサーバーの環境変数や秘密管理サービスに保存し、UnityのC#定数、クライアントバイナリ、ログ、公開Gitに含めません。

以前のダッシュボード画像は画面や秘密表示形式が変わるため、新しい構成図に置き換えています。

```text
Unityクライアント -- HTTPS / 利用者セッション --> 自社サーバー
自社サーバー -- OpenAI APIキー --> OpenAI API
自社サーバー <-- 応答 ---------------------+
Unityクライアント <-- {"answer":"..."} ----+
```

## 2. サーバーとRequest・Responseモデル

ローカル実験用にchat_server.pyを作成します。FastAPI等を導入し、サーバー環境変数でキーと使用可能なモデル名を指定してください。現在の公式モデル資料でプロジェクトから利用できるモデルを選択します。

```bash
pip install fastapi uvicorn openai
# サーバー起動前にOPENAI_API_KEYとOPENAI_MODELを環境変数に設定
uvicorn chat_server:app --host 127.0.0.1 --port 8000
```

```python
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI

app = FastAPI()
client = OpenAI()

class ChatRequest(BaseModel):
    prompt: str

@app.post("/chat")
def chat(req: ChatRequest):
    if not req.prompt.strip() or len(req.prompt) > 4000:
        raise HTTPException(400, "Invalid prompt")
    response = client.responses.create(
        model=os.environ["OPENAI_MODEL"],
        input=req.prompt,
        max_output_tokens=300
    )
    return {"answer": response.output_text}
```

OpenAI SDKが提供元専用の要求を作り、応答を処理します。Unity側にはpromptという要求とanswerという応答の簡単なJSONインターフェースを提供します。loopbackへのバインドは開発実験のみです。外部公開前にはアプリ認証、使用量制限、HTTPS、適切なエラー処理を追加します。

## 3. UnityWebRequestによる通信

GPTClient.csを作成しGameObjectへ追加します。UIからcoroutineを呼び出します。クライアントに提供元の秘密キーは不要です。

```csharp
using System;
using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

public class GPTClient : MonoBehaviour {
    [Serializable] private class ChatRequest { public string prompt; }
    [Serializable] private class ChatResponse { public string answer; }

    public string endpoint = "http://127.0.0.1:8000/chat";

    public IEnumerator Ask(string prompt, Action<string> onResult,
                           Action<string> onError) {
        var data = Encoding.UTF8.GetBytes(JsonUtility.ToJson(
            new ChatRequest { prompt = prompt }));
        using (var req = new UnityWebRequest(endpoint, "POST")) {
            req.uploadHandler = new UploadHandlerRaw(data);
            req.downloadHandler = new DownloadHandlerBuffer();
            req.SetRequestHeader("Content-Type", "application/json");
            req.timeout = 30;
            yield return req.SendWebRequest();

            if (req.result != UnityWebRequest.Result.Success) {
                onError?.Invoke($"Request failed: {req.responseCode}");
                yield break;
            }
            ChatResponse response;
            try {
                response = JsonUtility.FromJson<ChatResponse>(req.downloadHandler.text);
            } catch (Exception) {
                response = null;
            }
            if (response == null || string.IsNullOrEmpty(response.answer)) {
                onError?.Invoke("Invalid or empty response");
                yield break;
            }
            onResult?.Invoke(response.answer);
        }
    }
}
```

例えばStartCoroutine(client.Ask(inputText, ShowAnswer, ShowError))で呼び出せます。UI更新はメインスレッドで行います。ローカルHTTP通信はUnity側の開発設定が必要な場合があります。本番はHTTPSを使います。また別端末から127.0.0.1を指すと開発PCではなくその端末になる点に注意します。

## 4. 検証

既知のprompt、空・不正入力、サーバータイムアウト、上流サービスエラーを試します。秘密キーや利用者の機密入力をログ出力せずHTTPステータスを確認してください。旧例にはAuthorizationヘッダーの空白欠落やCompletion応答形式の混同があったため修正しました。一度の推論成功だけで全エラー対応が正しいとは判断しません。

## 2023年のデモ

<video width="70%" controls="controls" preload="metadata">
  <source src="/assets/images/post/Algorithm/AI/gpt_api_000.mp4" type="video/mp4">
</video>

映像は当時のUnity実験、上記コードは更新された構成を表します。

## 参考資料

- [OpenAI Developer Quickstart](https://developers.openai.com/api/docs/quickstart)
- [OpenAI API authentication](https://developers.openai.com/api/reference/overview)
