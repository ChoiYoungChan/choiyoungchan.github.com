---
layout: single
lang: ja
locale: ja-JP
title: "UnityでJSONデータを読み書きする：JsonUtility・Newtonsoft.Json"
excerpt: "データクラス定義、直列化、persistentDataPathへの保存、JSON読み込みと不正データ処理を説明します。"
description: "データクラス定義、直列化、persistentDataPathへの保存、JSON読み込みと不正データ処理を説明します。"
permalink: /ja/unity-code/unity-json/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-15
last_modified_at: 2027-01-01
---

## UnityデータのJSON

JSONは通信、設定、セーブファイルなどで使うテキスト形式です。多くのXML形式より簡潔で読みやすく、Serializerを利用するとオブジェクトと文字列を変換できます。一方、カンマ、括弧、引用符、型などの構文が正しくなければなりません。構文解析が成功しても有効なゲームデータとは限りません。

関連：[UnityのCSV](/unity%20code/unity-csv/)・[PlayerPrefs](/unity%20code/playerpref/)。

## データ型の定義

構造に合ったライブラリを選びます。UnityのJsonUtilityはUnityのシリアライズ規則（フィールド、対応型、Serializable属性）に従います。Newtonsoft.Jsonはプロパティ、より複雑な構造、名前マッピングなどを扱えます。MiniJSONはDictionaryやList形式を扱う別のライブラリなので、導入方法と型変換ルールを確認します。

Newtonsoft.Jsonを導入・参照した状態で、構造体、クラス、JSONプロパティ名を定義する例です。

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

## メモリ上で直列化する

PlayerDataはフィールドベースのクラスなのでJsonUtilityで文字列へ変換し、逆変換できます。

```csharp
var player = new PlayerData { playerName = "Player", level = 10, experience = 99.5f };
string json = JsonUtility.ToJson(player);
Debug.Log(json);
PlayerData loaded = JsonUtility.FromJson<PlayerData>(json);
Debug.Log(loaded.playerName + ": " + loaded.level);
```

Personの自動プロパティやStatusDataのJsonProperty属性を使う場合は、JsonUtilityが同じ規則で処理するとは限らないためNewtonsoft.JsonのSerializerを利用します。

## ローカルファイルへの保存と読み込み

端末ごとのユーザーデータ保存先にはApplication.persistentDataPathを使います。次の例は同一Loaderコードの繰り返しではなく、SaveDataとLoadDataを別々に実装しています。直列化した文字列をUTF-8で書き込み、同じ文字コードで読みます。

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

初期化後、有効なPlayerDataをSaveDataに渡し、LoadDataで読み込みます。nullが返る場合は初回の未保存か読み込み異常か区別し、既存データを黙って上書きしないようにします。保存時のI/Oエラーは呼び出し元で扱い、失敗がわかる状態にします。

## 動作確認

非ASCII文字を含むデータを保存・読み込みし、値が一致することを確認します。ファイルなし、不正なJSON、想定外の型、無効な数値も試します。実運用のセーブではスキーマのバージョン管理と原子的な置換・バックアップ方式を検討し、書き込み中断時に以前の正常データを失わないようにします。JSONは暗号化ではないので、クライアント側セーブを信頼できる権利情報や秘密情報の保管先とはみなさないようにします。
