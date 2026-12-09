---
title: iOSとAndroidでのテスト
description: iOSの内部TestFlightと、Androidの内部テスト向けに作成したAPKについて。
slug: testing-on-ios-and-android
lang: ja
category: devlog
translation_of: en
keywords: Blushlab
copy_review: iris 2026-12-07
published: 2026-12-09T13:15+09:00
---
BlushlabはiOSとAndroid向けに開発中です。iOSのビルドは内部TestFlightにあり、Androidは内部テスト用のAPKを作成しました。

ビルドを使うと、アプリを開く、モードを選ぶ、メイク道具を試すといった最初の操作を確かめられます。端末によって画面の配置がどう見えるかも確認できます。

## よくある質問

### iOSビルドはどのようにテストしていますか？

iOSビルドには内部TestFlightを利用しています。

### Android用には何を準備しましたか？

内部テスト用のAPKを作成しました。

### それぞれのプラットフォーム向けに用意する理由は？

アプリの起動、画面の配置、道具を操作したときの反応をプラットフォームごとに確認するためです。
