---
layout: single
lang: en
locale: en-US
title: "Read and write JSON in Unity with JsonUtility and Newtonsoft.Json"
excerpt: "Define data classes, serialize game state, write a JSON file under persistentDataPath and handle malformed input."
description: "Define data classes, serialize game state, write a JSON file under persistentDataPath and handle malformed input."
permalink: /en/unity-code/unity-json/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-15
last_modified_at: 2027-01-01
---

## JSON for Unity data

JSON is a text format used for network data, settings and save files. Compared with many XML formats it is compact and readable, and serializers make converting between objects and text convenient. However commas, braces, quoting and types must be valid; parsed structure alone does not guarantee valid game state.

See related posts: [CSV in Unity](/unity%20code/unity-csv/) and [PlayerPrefs](/unity%20code/playerpref/).

## Define serializable data

Choose a library appropriate for the structure. Unity's JsonUtility uses Unity serialization rules (fields, supported types and [Serializable]); Newtonsoft.Json supports many richer structures, property-based contracts and custom field names. MiniJSON is another library that may produce dictionary/list representations; follow its integration and type-conversion rules.

With Newtonsoft.Json installed and referenced, define ordinary structures, classes and optional property-name mappings:

```csharp
using System;
using Newtonsoft.Json;

public struct Person
{
    public string Name { get; set; }
    public int Age { get; set; }
    public int Level { get; set; }
    public int Hp { get; set; }
}

public class StatusData
{
    [JsonProperty("stage_id")] public int StageId { get; set; }
    [JsonProperty("question")] public string Question { get; set; }
    [JsonProperty("hint")] public string Hint { get; set; }
    [JsonProperty("hint_count")] public int HintCount { get; set; }
    [JsonProperty("privacy_policy_link")] public string PrivacyPolicyLink { get; set; }
    [JsonProperty("share_link")] public string ShareLink { get; set; }
}

[Serializable]
public class PlayerData
{
    public string playerName;
    public int level;
    public float experience;
}
```

## Serialize in memory

For PlayerData, JsonUtility can convert the field-based class to a string and back:

```csharp
var player = new PlayerData { playerName = "Player", level = 10, experience = 99.5f };
string json = JsonUtility.ToJson(player);
Debug.Log(json);
PlayerData loaded = JsonUtility.FromJson<PlayerData>(json);
Debug.Log(loaded.playerName + ": " + loaded.level);
```

For Person's automatic properties and StatusData's JsonProperty attributes, use the Newtonsoft.Json serializer instead of expecting JsonUtility to follow the same contract.

## Write and read a local file

Use Application.persistentDataPath for device-dependent user data storage. The sample implements a distinct SaveData and LoadData rather than using the same loader twice. It serializes a string to UTF-8 and reads it back with matching encoding.

```csharp
using System;
using System.IO;
using System.Text;
using Newtonsoft.Json;
using UnityEngine;

public class JsonStore : MonoBehaviour
{
    string filePath;
    void Awake()
    {
        filePath = Path.Combine(Application.persistentDataPath, "playerData.json");
    }

    public void SaveData(PlayerData data)
    {
        string json = JsonConvert.SerializeObject(data, Formatting.Indented);
        File.WriteAllText(filePath, json, new UTF8Encoding(false));
    }

    public PlayerData LoadData()
    {
        if (!File.Exists(filePath)) return null;
        try
        {
            string json = File.ReadAllText(filePath, Encoding.UTF8);
            var result = JsonConvert.DeserializeObject<PlayerData>(json);
            if (result == null || result.level < 0 || result.experience < 0)
                throw new JsonException("Invalid player data");
            return result;
        }
        catch (IOException e)
        {
            Debug.LogError(e.Message);
            return null;
        }
        catch (JsonException e)
        {
            Debug.LogError(e.Message);
            return null;
        }
    }
}
```

Call SaveData with a valid PlayerData and LoadData after initialization. If LoadData returns null, distinguish a missing initial save from an error rather than silently overwriting data. Handle save I/O errors at the call site and provide a visible failure state.

## Verification

Save and load a record containing non-ASCII characters. Confirm values match. Try a missing file, malformed JSON, unexpected field types and invalid numeric values. A production save should include schema versioning and an atomic replace/backup strategy to avoid losing the last good save when a write is interrupted. JSON is not encryption; do not treat a client save file as trusted entitlement or secret storage.
