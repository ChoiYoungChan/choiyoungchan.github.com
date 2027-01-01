---
title:  "[UE4] 언리얼 엔진 C++ 파일 삭제 완벽 가이드: 안전하고 깔끔하게 파일 제거하기"
excerpt: remove Cpp file in UE4

categories:
  - UE4
tags:
  - [UE4, remove Cpp file, 언리얼]

toc: true
toc_sticky: true
 
date: 2023-09-20
last_modified_at: 2027-01-02
---

## C++ 파일 삭제는 코드뿐 아니라 에셋 참조까지 바꿀 수 있습니다

언리얼 프로젝트에서 클래스의 .h와 .cpp를 제거하는 일은 일반 C++ 컴파일 대상에서 파일을 삭제하는 것보다 복잡할 수 있습니다. UCLASS 등 리플렉션 대상은 Blueprint, 레벨, Data Asset에서 참조될 수 있기 때문입니다. 클래스 삭제로 얻는 공간보다 참조 손실을 막는 것이 중요합니다.

![클래스 코드와 Blueprint 참조, 빌드 파일의 관계](/assets/images/editorial/ue-remove-cpp-class.svg)

## 1. 실제로 사용 중인지 먼저 확인

가령 AOldEnemy 클래스를 제거하려면 다음 부분을 찾습니다.

- C++의 #include, 전방 선언, 상속과 생성 코드.
- Content Browser에서 Blueprint의 부모 클래스, 해당 Actor의 레벨 배치, Reference Viewer의 참조.
- Config 및 프로젝트의 클래스 경로 문자열, 플러그인 모듈 의존성.
- 최근 변경 내역과 미커밋 파일.

~~~text
git status --short
git grep -n "AOldEnemy" -- Source Config
~~~

git grep은 텍스트 파일의 검색 예시입니다. Blueprint나 .uasset의 바이너리 참조는 별도 Editor 도구에서 확인해야 합니다. 실제 헤더명과 클래스명으로 바꾸어 실행합니다.

## 2. 제거 범위를 작게 유지

1. 클래스 참조가 있는 Blueprint는 필요한 데이터와 부모 클래스 교체 방법을 확인합니다. 파일 제거 전 해당 에셋의 부모를 새 클래스에 맞게 변경하고 저장합니다.
2. 클래스와 모듈의 C++ 호출부를 정리해 기존 빌드가 정상인지 확인합니다.
3. 관련 소스와 클래스가 사용되지 않는지 확인한 뒤 Editor를 종료하고 의도한 .h 및 .cpp만 버전 관리에 삭제로 기록합니다.
4. 필요한 경우 현재 엔진 설치의 프로젝트 파일 생성 기능을 이용해 IDE 프로젝트를 재생성합니다.
5. Editor를 다시 열기 전 해당 Target의 전체 C++ 빌드 및 UHT 결과를 확인합니다.

## 3. 다시 생성되는 파일과 보존할 파일을 구분

| 경로 | 의미 |
|---|---|
| Source, Content, Config | 사용자 코드·에셋·설정, 보존 |
| Intermediate | 빌드 중간 파일, 재생성 가능하나 먼저 정상 빌드 시도 |
| Binaries | 빌드 결과물, 외부 바이너리나 직접 배포된 플러그인은 예외 |
| Saved | 자동 저장·로그·설정 등 편집 복구에 필요한 파일이 있을 수 있음 |

Saved 등 폴더를 무조건 삭제하지 않습니다. 캐시 문제임이 확인되면 복제본에서 해당 부분만 정리하거나 백업 후 이름을 바꿔 재생성하는 방식을 고려하세요.

## 4. 제거 후 검증

대체 클래스를 둔 경우 필요한 경우 클래스 이름 변경과 Core Redirects를 검토합니다. 단순 삭제에 Redirect를 무조건 넣거나 잘못된 클래스로 연결하지 않습니다. 프로젝트 열기, 영향을 받는 맵/Blueprint 로드, Cook 및 대상 플랫폼 빌드에서 오류가 없는지 확인하고 버전 관리 diff로 예상외 삭제를 찾습니다. 에셋의 부모 클래스가 사라져 로드할 수 없다면 삭제 변경을 복원한 후 안전한 마이그레이션부터 수행합니다.

[Unreal Engine 공식 Core Redirects](https://dev.epicgames.com/documentation/en-us/unreal-engine/core-redirects-in-unreal-engine)

[Top](#){: .btn .btn--primary }{: .align-right}
