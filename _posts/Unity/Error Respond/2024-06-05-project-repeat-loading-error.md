---
title:  "[Unity] 프로젝트 무한로딩 해결 방법"
excerpt: Responding to Infinite loading error

categories:
  - Unity Error Respond
tags:
  - [Unity, 유니티, Infinite loading, 무한로딩]

toc: true
toc_sticky: true
 
date: 2024-06-05
last_modified_at: 2027-01-02
---

## Unity 프로젝트 무한 로딩은 한 가지 원인으로 단정할 수 없습니다

Unity Hub에서 프로젝트를 열었는데 Editor가 계속 멈춘 것처럼 보이면 에셋 임포트·스크립트 컴파일·패키지 복원·라이선스 등 어떤 단계인지 확인해야 합니다. 대규모 프로젝트의 최초 임포트는 오래 걸릴 수 있으므로 로그가 진행 중인지 확인합니다. 작업 디렉터리와 캐시를 함부로 초기화하기 전에 사용자 변경 사항을 보호합니다.

![로그 확인에서 원인별 복구로 이동하는 진단 순서](/assets/images/editorial/unity-project-loading-diagnosis.svg)

## 1. 로그로 멈춘 구간 확인

Unity가 아직 열려 있다면 작업 관리자에서 CPU·디스크 사용량을 살펴보고 Editor.log 또는 Hub 로그의 마지막 오류와 갱신 시간을 확인합니다. Windows에서는 Editor.log가 일반적으로 사용자 AppData의 Local/Unity/Editor/Editor.log에 있고 macOS에서는 ~/Library/Logs/Unity/Editor.log에 있습니다.

| 증상·로그 | 우선 확인 |
|---|---|
| Importing asset / shader compilation 반복 | 최근 변경된 에셋·셰이더, 사용 가능 디스크 |
| Package Manager 다운로드 실패 | Packages/manifest.json 및 잠금 파일, 네트워크 연결 |
| Compilation error | 첫 컴파일 오류, Assembly Definition 및 스크립트 |
| Licensing 오류 | Unity Hub에서 정상 재인증 또는 공식 지원 |
| 같은 파일 접근 실패 | 파일 권한, 동기화 폴더, 실행 중인 프로세스 |

## 2. 비파괴 순서로 원인을 좁힙니다

1. Editor와 Hub의 실제 상태 및 정확한 오류를 기록합니다.
2. 사용 중인 Unity Editor 버전이 ProjectSettings/ProjectVersion.txt의 버전과 일치하는지 확인합니다.
3. 프로젝트의 Assets 및 .meta, Packages, ProjectSettings와 미커밋 변경을 백업합니다.
4. 최근 추가된 리소스나 패키지를 별도 복제본에서 제외해 문제가 재현되는지 확인합니다.
5. Editor를 종료한 후 Library 캐시를 삭제하는 대신 우선 이름을 다른 이름으로 바꾸어 재생성 테스트를 진행합니다. 충분한 저장 공간을 확보합니다.
6. 캐시 재생성 후에도 실패한다면 로그 기준으로 패키지/플러그인 버전 호환성과 공식 라이선스 상태를 검토합니다.

Library의 재생성은 시간이 걸리고 모든 문제를 해결하지는 않습니다. Assets의 .meta나 Packages 잠금 파일을 임의 삭제하면 원래 의존성 및 연결 관계가 변경될 수 있습니다. 라이선스 파일 직접 삭제 또는 설정 전체 초기화를 첫 대응으로 하지 않습니다.

## 3. 재현 결과를 비교하기

가령 복제본에서 최근 추가된 패키지를 제외한 경우만 로딩이 성공한다면 패키지 호환성이 결함 후보입니다. 이때 원본에 변경을 적용하기 전 잠금 파일의 변경과 실제 Editor 버전을 비교합니다. 단순 재부팅으로 문제가 사라졌더라도 처음 오류 메시지와 발생 조건을 보존하세요.

[Unity 공식 로그 파일 안내](https://docs.unity3d.com/Manual/log-files.html) · [Unity Package Manager](https://docs.unity3d.com/Manual/Packages.html)

[Top](#){: .btn .btn--primary }{: .align-right}
