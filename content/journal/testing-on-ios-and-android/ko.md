---
title: iOS와 Android에서 테스트하기
description: iOS 내부 TestFlight와 Android 내부 테스트용 APK를 준비한 이야기입니다.
slug: testing-on-ios-and-android
lang: ko
category: devlog
keywords: Blushlab
copy_review: iris 2026-12-07
published: 2026-12-09T13:15+09:00
---
블러쉬랩은 iOS와 Android용으로 개발 중입니다. iOS 빌드는 내부 TestFlight에 올라갔고, Android는 내부 테스트용 APK를 빌드했습니다.

빌드에서는 앱 열기, 모드 고르기, 화장 도구 써 보기처럼 처음 사용하는 기능을 확인할 수 있습니다. 플랫폼마다 화면 배치와 조작에서 차이가 있는지도 살펴봅니다.

## 자주 묻는 질문

### iOS 빌드는 어떻게 테스트하나요?

iOS 빌드는 내부 TestFlight를 이용합니다.

### Android용으로는 무엇을 준비했나요?

내부 테스트용 APK를 빌드했습니다.

### 두 플랫폼의 빌드를 따로 준비하는 이유는 무엇인가요?

플랫폼마다 앱 시작, 화면 배치, 도구 조작을 확인할 수 있기 때문입니다.
