---
title:  "[Git] 깃허브 데스크톱(GitHub Desktop) 사용 방법 완벽 총정리: 초보자도 쉽게 이해하는 깃 버전 관리"
excerpt: "GitHub Desktop 설치, 커밋, 푸시, 브랜치 및 충돌 해결을 정리하고 AI 코딩 결과를 안전하게 검토하는 실전 절차를 소개합니다."

categories:
  - Git
tags:
  - [Github, Git, GitHub Desktop, 깃, 깃허브 데스크톱]

toc: true
toc_sticky: true
 
date: 2025-02-20
last_modified_at: 2027-01-02
---

# 깃허브 데스크톱(GitHub Desktop) 사용 방법 완벽 총정리: 초보자도 쉽게 이해하는 깃 버전 관리

깃허브 데스크톱(GitHub Desktop)은 깃(Git) 버전 관리 시스템을 GUI 환경에서 쉽게 사용할 수 있도록 도와주는 도구입니다. 복잡한 명령어를 몰라도 마우스 클릭만으로 깃 저장소를 관리하고 협업할 수 있어, 초보자부터 숙련된 개발자까지 폭넓게 사용됩니다. 이 글에서는 깃허브 데스크톱의 설치부터 고급 활용법까지, 깃 버전 관리에 필요한 모든 것을 자세히 설명하겠습니다.

## 1. 깃허브 데스크톱 설치 및 설정

### 1.1. 깃허브 데스크톱 다운로드 및 설치

1.  [깃허브 데스크톱 공식 웹사이트](https://desktop.github.com/)에서 운영체제에 맞는 설치 파일을 다운로드합니다.
2.  다운로드한 설치 파일을 실행하고 안내에 따라 설치를 진행합니다.

### 1.2. 깃허브 계정 연결

1.  깃허브 데스크톱을 실행하고 Windows에서는 `File > Options`, macOS에서는 `GitHub Desktop > Settings`를 선택합니다.
2.  `Accounts` 탭에서 `Sign in to GitHub.com` 버튼을 클릭하고 깃허브 계정으로 로그인합니다.
3.  깃허브 계정 연결이 완료되면 깃허브 저장소를 깃허브 데스크톱에서 관리할 수 있습니다.

### 1.3. 깃 설정

1.  `File > Options` 메뉴를 선택하고 `Git` 탭으로 이동합니다.
2.  `Name`과 `Email`을 입력합니다. 이 정보는 커밋(commit) 기록에 사용됩니다.
3.  원하는 텍스트 편집기(Text Editor)를 선택합니다. 이 편집기는 커밋 메시지 작성, 충돌 해결 등에 사용됩니다.

## 2. 깃허브 저장소 관리

### 2.1. 로컬 저장소 생성

1.  `File > New repository...` 메뉴를 선택합니다.
2.  `Local path`에 저장소를 생성할 폴더 경로를 입력합니다.
3.  `Name`에 저장소 이름을 입력합니다.
4.  `Description`에 저장소에 대한 설명을 입력합니다.
5.  `.gitignore` 템플릿과 라이선스를 선택합니다. (선택 사항)
6.  `Create repository` 버튼을 클릭하여 로컬 저장소를 생성합니다.

### 2.2. 원격 저장소 클론

1.  `File > Clone repository...` 메뉴를 선택합니다.
2.  `URL`에 클론할 원격 저장소의 URL을 입력합니다.
3.  `Local path`에 저장소를 클론할 폴더 경로를 입력합니다.
4.  `Clone` 버튼을 클릭하여 원격 저장소를 클론합니다.

### 2.3. 변경 사항 커밋

1.  변경 사항이 발생하면 깃허브 데스크톱의 `Changes` 탭에 변경된 파일 목록이 표시됩니다.
2.  커밋할 파일을 선택하고 `Summary`와 `Description`에 커밋 메시지를 작성합니다.
3.  `Commit to <현재 브랜치>` 버튼을 클릭하여 선택한 변경 사항을 로컬 저장소에 커밋합니다. 커밋만으로는 원격 저장소가 바뀌지 않습니다.

### 2.4. 원격 저장소에 푸시

1.  로컬 저장소의 커밋을 원격 저장소에 반영하려면 `Push origin` 버튼을 클릭합니다.
2.  원격 저장소에 푸시가 완료되면 깃허브 웹사이트에서 변경 사항을 확인할 수 있습니다.

### 2.5. 원격 저장소에서 풀

1.  먼저 `Fetch origin`으로 원격 변경 사항을 확인하고, 업데이트가 있으면 `Pull origin`으로 현재 로컬 브랜치에 반영합니다.
2.  원격 저장소의 변경 사항이 로컬 저장소에 병합됩니다.

## 3. 브랜치 관리

### 3.1. 브랜치 생성

1.  `Current Branch` 드롭다운 메뉴를 클릭하고 `New branch...`를 선택합니다.
2.  브랜치 이름을 입력하고 `Create branch` 버튼을 클릭하여 새 브랜치를 생성합니다.

### 3.2. 브랜치 전환

1.  `Current Branch` 드롭다운 메뉴에서 전환할 브랜치를 선택합니다.
2.  선택한 브랜치로 작업 환경이 전환됩니다.

### 3.3. 브랜치 병합

1.  변경을 받을 대상 브랜치를 먼저 체크아웃하고 `Branch > Merge into current branch...` 메뉴를 선택합니다.
2.  병합할 브랜치를 선택하고 `Create merge commit` 버튼을 클릭하여 브랜치를 병합합니다.

## 4. 충돌 해결

### 4.1. 충돌 발생

1.  브랜치 병합 또는 풀 과정에서 충돌이 발생하면 깃허브 데스크톱에 충돌이 발생한 파일 목록이 표시됩니다.
2.  충돌이 발생한 파일을 텍스트 편집기로 열어 충돌 부분을 확인합니다.

### 4.2. 충돌 해결

1.  충돌 부분을 수동으로 수정하고 파일을 저장합니다.
2.  깃허브 데스크톱에서 `Mark as resolved` 버튼을 클릭합니다.
3.  모든 충돌을 해결하고 `Commit merge` 버튼을 클릭하여 병합을 완료합니다.

## 5. 고급 기능

### 5.1. 저장소 설정

1.  `Repository > Repository settings...` 메뉴를 선택하여 저장소 설정을 변경할 수 있습니다.
2.  `.gitignore` 파일 편집, 브랜치 관리, 원격 저장소 설정 등을 수행할 수 있습니다.

### 5.2. 히스토리 확인

1.  `History` 탭에서 커밋 히스토리를 확인할 수 있습니다.
2.  커밋 상세 정보, 변경된 파일 목록 등을 확인할 수 있습니다.

### 5.3. 스태시(Stash)

1.  작업 중인 변경 사항을 임시로 저장하려면 Changes 탭의 변경 파일 목록 제목을 우클릭해 `Stash All Changes`를 선택합니다. 브랜치를 전환할 때 미커밋 변경을 가져갈지, 현재 브랜치에 남겨둘지 선택할 수도 있습니다.
2.  `Changes` 탭의 `Stashed Changes`에서 `Restore`를 선택해 복원합니다. 복원 전 현재 브랜치와 변경 상태를 확인하고, 필요한 작업을 실수로 버리지 않도록 합니다.

## 6. 실전: AI가 작성한 코드의 변경 범위를 검토하기

AI 코딩 도구를 사용하거나 동료에게 코드 수정 작업을 맡긴 다음에는 커밋부터 하지 말고 `Changes` 탭을 먼저 확인합니다.

1. 변경 파일의 목록과 각 파일의 차이(Diff)를 확인합니다. 요청하지 않은 파일, 비밀키, 임시 로그가 포함되지 않았는지 확인합니다.
2. 커밋에 포함할 파일만 체크하고, 필요한 경우 잘못 추가된 내용을 에디터에서 수정합니다. 기존 미커밋 작업을 무조건 삭제하거나 덮어쓰지 않습니다.
3. 각 수정 기능의 정상·오류 테스트를 실행합니다. 예를 들어 재고 차감 기능의 수량 0, 음수, 재고와 같은 수량을 각각 확인합니다.
4. 검증을 마친 뒤 변경 이유가 드러나는 짧은 메시지로 커밋하고 `Push origin`을 선택합니다.

개발 초기에는 테스트용 브랜치에서 실험하고, 검증된 변경을 병합하는 습관이 좋습니다. GitHub Desktop의 GUI로 변경 파일을 확인할 수 있으며 더 세밀한 검토에는 터미널의 `git diff`, `git diff --cached`가 유용합니다. 자세한 코드 예제와 테스트 방법은 [AI 코드 검증 가이드](/ai/ai-coding-git-diff-test/)에서 설명합니다.



## 8. 이미 Push한 변경을 되돌리는 안전한 방법

팀원과 공유한 브랜치에서 수정 내용이 잘못된 경우 기존 커밋을 없애는 대신 반대 변경을 기록하는 revert를 사용한다. History에서 대상 커밋을 확인하고 Revert Changes in Commit을 선택하면 역변경 커밋을 생성할 수 있다. 다음 명령은 임시 저장소에서 같은 개념을 재현한다.

![공유 브랜치의 잘못된 커밋 되돌리기](/assets/images/editorial/git-github-desktop-deep-dive.svg)

*기존 커밋 → Revert: 역변경 추가 → 기록 보존*

~~~bash
#!/usr/bin/env bash
set -eu
repo=$(mktemp -d)
trap 'rm -rf "$repo"' EXIT
cd "$repo"
git init -q -b main
git config user.name Demo
git config user.email demo@example.invalid
echo stable > config.txt
git add config.txt
git commit -qm initial
echo bad > config.txt
git commit -qam bad
git revert --no-edit HEAD >/dev/null
test "$(cat config.txt)" = stable
test "$(git rev-list --count HEAD)" = 3
git log --oneline
~~~

예상 결과는 초기 커밋, 잘못된 커밋, Revert 커밋 세 개가 남고 파일은 stable로 복원된다. 실제 공유 브랜치에서는 Fetch origin 후 변경 차이와 CI 결과를 확인하고 Push한다. 나중에 만들어진 커밋이 동일 부분을 수정했다면 revert 충돌이 발생할 수 있다. 커밋에 비밀값이 노출된 경우 revert만으로 과거 기록을 제거할 수 없으므로 키 폐기·교체가 필요하다. [GitHub Desktop Revert 공식 문서](https://docs.github.com/en/desktop/managing-commits/reverting-a-commit-in-github-desktop).

### 공식 참고 자료

- [GitHub Desktop 공식 문서](https://docs.github.com/en/desktop)
- [스태시 저장 및 복원](https://docs.github.com/en/desktop/making-changes-in-a-branch/stashing-changes-in-github-desktop)

## 7. 결론

깃허브 데스크톱은 깃 버전 관리를 쉽고 효율적으로 수행할 수 있도록 도와주는 강력한 도구입니다. 특히 실무에서도 sourcetree와 함께 많이 사용하는 버전 관리 툴이니 깃허브 데스크톱의 여러 기능을 익히고 활용하여 효과적인 협업 환경을 구축하고 코드 관리를 하는것을 익혀두시는 것을 강력히 추천합니다.
<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
