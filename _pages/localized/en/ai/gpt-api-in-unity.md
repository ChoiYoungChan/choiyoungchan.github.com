---
layout: single
lang: en
locale: en-US
title: "Using the GPT API with Unity: JSON requests and secure backend integration"
excerpt: "Connect Unity applications to GPT through a server-side API key, corrected JSON request/response models and UnityWebRequest."
description: "Connect Unity applications to GPT through a server-side API key, corrected JSON request/response models and UnityWebRequest."
permalink: /en/ai/gpt-api-in-unity/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-04-08
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Overview

AI APIs can power chatbots, applications and game experiences in Unity and Unreal Engine. Classical game AI already includes tools such as [Unity NavMesh](https://choiyoungchan.github.io/unity/navmesh/) for pathfinding, while language models can support text interaction and development assistance. This tutorial was originally published in 2023; the integration below updates the earlier experiment to avoid placing a secret API key in a distributed executable.

Original demonstration repository: [Unity_GPT3.5inUnity](https://github.com/ChoiYoungChan/Unity_GPT3.5inUnity). It represents the historical implementation and should not be copied as current production authentication or request handling.

## 1. API account and key

Create an API project/key through the [OpenAI developer platform](https://platform.openai.com/api-keys), and verify account billing and usage limits. API billing is separate from the ChatGPT subscription. Store the key in a server environment variable or secret manager; it must not be in Unity C# constants, client binaries, logs, or a public Git repository.

The original dated dashboard illustrations are replaced here with an architecture diagram because interfaces and secret display formats change.

```text
Unity client -- HTTPS / app session --> Your backend
Your backend -- OpenAI API key --> OpenAI API
Your backend <-- response -----------------+
Unity client <-- {"answer":"..."} ---------+
```

## 2. Server request and response models

For a local demonstration create a FastAPI server in chat_server.py. Install the required packages and configure the secret and model name in the server environment. Choose an API model supported by your project using the current official model documentation.

```bash
pip install fastapi uvicorn openai
# Export OPENAI_API_KEY and OPENAI_MODEL on the server before startup.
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

The OpenAI SDK creates the provider-specific request and reads the response. The Unity-facing interface is deliberately simple: request field prompt, response field answer. Binding to loopback is intended for local development only. Before enabling remote access, implement application authentication, rate/usage limits, HTTPS and bounded error handling.

## 3. UnityWebRequest client

Create GPTClient.cs, attach to a GameObject and call the provided coroutine from the UI. The client does not include the provider key.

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

A caller can use StartCoroutine(client.Ask(inputText, ShowAnswer, ShowError)). Keep Unity UI updates on the main thread. For local HTTP development the Unity player may require a permitted local connection setting; use HTTPS for release. If your Unity client runs on a different device, 127.0.0.1 refers to that device, not your development PC.

## 4. Verify the request

Check a known prompt, malformed/blank input, server timeout and upstream failure. Inspect HTTP response/status without writing private prompt content or secrets into logs. This improves on the old direct request, which omitted a required space in the Authorization header and mixed completion response types. A first successful inference is not proof of correct integration for all errors.

## Original 2023 demonstration

<video width="70%" controls="controls" preload="metadata">
  <source src="/assets/images/post/Algorithm/AI/gpt_api_000.mp4" type="video/mp4">
</video>

The video documents the earlier Unity experiment; current architecture and API schemas are described above.

## References

- [OpenAI Developer Quickstart](https://developers.openai.com/api/docs/quickstart)
- [OpenAI API authentication](https://developers.openai.com/api/reference/overview)
