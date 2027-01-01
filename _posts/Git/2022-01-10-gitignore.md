---
title:  "[Git] .gitignore(무시할 파일 목록)을 만드는법"
excerpt: .gitignore(무시할 파일 목록)을 만드는법에 관하여

categories:
  - Git
tags:
  - [Github, Git, .gitignore]

toc: true
toc_sticky: true
 
date: 2022-01-10
last_modified_at: 2027-01-02
---

## .gitignore로 무엇을 관리하는가?

.gitignore는 Git이 아직 추적하지 않는 파일 중 특정 패턴과 일치하는 파일을 기본적으로 무시하도록 하는 규칙 파일입니다. 빌드 출력, 캐시, IDE의 개인 설정 등 다시 만들 수 있는 파일을 커밋하지 않을 때 유용합니다. 이미 추적 중인 파일은 규칙을 추가하더라도 자동으로 추적 해제되지 않습니다.

## 프로젝트를 만들 때 생성

GitHub에서 저장소를 생성할 때 프로젝트 유형에 맞는 템플릿을 선택할 수 있습니다.

![GitHub 새 저장소의 gitignore 템플릿 선택 화면](https://user-images.githubusercontent.com/40765022/148752883-c7697b8c-3fd4-4157-ab96-ad8b50be26c2.png)

기존 저장소라면 최상위 디렉터리에 .gitignore를 직접 추가합니다. Windows에서 파일명이 .gitignore.txt가 되지 않도록 주의합니다.

![터미널에서 파일을 생성하는 예](https://user-images.githubusercontent.com/40765022/148751318-a65f38e7-5eb2-4716-81c1-3ce30930041c.png)

![생성된 gitignore 파일](https://user-images.githubusercontent.com/40765022/148751360-d89b749a-b9dd-4c8b-b2db-59960038cee1.png)

[GitIgnore.io](https://www.toptal.com/developers/gitignore) 같은 서비스에서 프로젝트 규칙 예시를 참조할 수 있습니다.

![프로젝트 유형별 ignore 목록 생성 화면](https://user-images.githubusercontent.com/40765022/148751396-7af81d8b-41c3-4425-9444-cc7902121db6.png)

## Unity 프로젝트 예시

```gitignore
/[Ll]ibrary/
/[Tt]emp/
/[Oo]bj/
/[Ll]ogs/
/[Bb]uild/
*.csproj
*.sln
.env
!.env.example
```

처음 다섯 규칙은 저장소 루트 기준 디렉터리 패턴입니다. 실제 Unity 프로젝트에서는 Assets, Packages, ProjectSettings 및 필요한 .meta 파일을 함께 커밋해야 다른 환경에서도 참조를 복원할 수 있습니다. .sln과 .csproj도 Unity가 생성하는 경우만 제외하고, 직접 관리하는 .NET 프로젝트의 원본이라면 제외하지 않습니다.

## 규칙 결과 확인

```bash
git status --ignored
git check-ignore -v Library/cache.bin
git add .gitignore
git commit -m "Ignore generated Unity files"
```

git check-ignore -v는 어느 규칙에 일치했는지 보여줍니다. 이미 커밋된 생성 파일을 더 이상 추적하지 않으려면 대상 확인 후 `git rm --cached path/to/file`을 사용합니다. 실제 로컬 파일은 유지되지만 저장소에서는 삭제 상태가 되므로 팀의 영향도 확인합니다.

비밀키가 이전 커밋에 들어갔다면 .gitignore 추가만으로는 노출이 해결되지 않습니다. 해당 키를 폐기·교체하고 필요한 경우 이력 정리를 검토합니다. 참고: [Git gitignore 매뉴얼](https://git-scm.com/docs/gitignore).

[Top](#){: .btn .btn--primary }{: .align-right}
