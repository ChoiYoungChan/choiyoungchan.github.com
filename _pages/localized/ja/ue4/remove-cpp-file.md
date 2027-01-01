---
layout: single
lang: ja
locale: ja-JP
title: "Unreal EngineのC++クラスを不要な参照を残さず削除する"
excerpt: "依存関係の確認、ソース削除、プロジェクトファイル再生成、再ビルドを安全に進める方法。"
description: "依存関係の確認、ソース削除、プロジェクトファイル再生成、再ビルドを安全に進める方法。"
permalink: /ja/ue4/remove-cpp-file/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-20
last_modified_at: 2027-01-01
---

## C++クラスの削除前に
Unrealプロジェクトでは不要なクラスや誤って生成したクラスが残る場合があります。Content Browserは一般的なC++ソースエディターではないため、ファイルを直接削除することがあります。ただしリフレクション対象のUCLASSは、ファイル名の検索だけでは発見しにくいBlueprintアセット、レベル、ネイティブコードから参照されている可能性があります。

1. アセットや設定も含めて作業中の状態をコミットまたはバックアップします。
2. include、クラス参照、継承、Blueprintやレベルの参照を検索します。関連アセットはReference Viewerで確認し、必要に応じて子クラスや配置済みインスタンスを代替先へ移行します。
3. Unreal EditorとIDEを終了し、生成物の使用中やビルド中に作業しないようにします。

## 削除と再生成
1. プロジェクトフォルダのSource以下で対象.cppと.hを見つけ、参照されなくなったクラスだけを削除します。
2. 依存するinclude、ソース参照、必要ならモジュール設定を修正します。
3. 古い生成物が原因の場合はプロジェクト内の生成済みBinaries、Intermediateを削除し、キャッシュ破損時は.vsも検討します。プラグインの配布済みバイナリなど、同名のすべてのフォルダを削除可能とは考えません。Savedには自動保存、ログ、ローカル設定などがあるため無条件で削除しません。Content、Config、Plugins、Sourceは保持します。
4. Windowsでは.uprojectを右クリックしてGenerate Visual Studio project filesを選択します（または対応する生成コマンドを使用します）。
5. 対象エンジンのバージョンでソリューションを開き、Editorターゲットをビルドします。成功後に.uprojectを起動します。

## 問題の切り分け
削除ヘッダーへのコンパイルエラーはincludeの残存が疑われます。Unreal Header Toolのエラーはリフレクションや継承の参照を確認します。Blueprintのロード警告はネイティブ親クラスの欠落かもしれません。必要ならバージョン管理から復元し、正しく移行してから削除します。

Editorが不安定なら終了し、ソースの整合性を確認して関連する生成物だけを再生成・ビルドします。代表的なレベル、Blueprintコンパイル、ランタイムに関係する場合はパッケージテストも確認するのがよいでしょう。

## 復旧
Gitで削除されたファイルを正確に確認し、必要なものを既知コミットから復元できます。コミット前にgit statusとdiffを確認します。ソースの問題を広範囲の削除で隠さず、正常なビルドとアセットロードを検証します。

[Unreal Engine公式ドキュメント](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-cpp-programming-tutorials)も参照してください。
