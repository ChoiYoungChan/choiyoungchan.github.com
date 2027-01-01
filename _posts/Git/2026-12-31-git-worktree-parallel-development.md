---
title: "[Git] Git worktree 사용법: 브랜치를 바꾸지 않고 여러 작업을 동시에 개발하기"
excerpt: "작업 중인 파일을 보존하면서 기능 개발 및 긴급 버그 수정을 별도 디렉터리에서 진행하는 Git worktree 예제입니다."
categories:
  - "Git"
tags:
  - "Git"
  - "git worktree"
  - "브랜치"
  - "병렬 개발"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:10:00 +0900
permalink: /git/git-worktree-parallel-development/
---

## 작업 도중 다른 브랜치를 수정해야 한다면?

새 기능을 개발하다가 긴급한 버그 수정 요청을 받으면 기존 작업을 멈춰야 하는 상황이 생깁니다. 미커밋 변경이 있는 상태에서 git switch가 전환을 거절할 수도 있습니다. 임시 커밋이나 stash를 이용할 수 있지만 두 기능을 함께 실행하거나 비교해야 하면 번거롭습니다.

**Git worktree는 하나의 Git 저장소에 여러 작업 디렉터리를 연결하는 기능입니다.** 각 디렉터리는 자체 체크아웃과 인덱스를 가지며 커밋 객체와 일반적인 브랜치 참조 정보는 공유합니다.

## 1. 브랜치와 worktree 비교

| 방법 | 특징 | 사용 상황 |
| --- | --- | --- |
| git switch | 현재 디렉터리에서 브랜치 전환 | 한 번에 하나만 개발 |
| git stash | 수정 내용 임시 보관 | 짧은 작업 후 복귀 |
| git worktree | 별도 작업 디렉터리 연결 | 기능 개발과 버그 수정 병행 |
| git clone | 별도 저장소 복제 | 저장소 참조 상태도 독립 필요 |

worktree는 체크아웃 파일을 새로 생성하므로 디스크 공간이 전혀 늘지 않는 것은 아닙니다. 커밋 객체는 공유합니다.

## 2. 기능 개발과 긴급 수정 분리

최초 커밋이 존재하는 Git 프로젝트 my-project에서 작업한다고 가정합니다. 기본 브랜치는 main입니다.

```bash
git switch -c feature/report
git status --short
git worktree add -b fix/login ../my-project-fix main
git worktree list
```

예상 목록(경로·해시는 환경에 따라 달라집니다):

```text
/work/my-project      abc1234 [feature/report]
/work/my-project-fix  abc1234 [fix/login]
```

기존 디렉터리에서는 보고서 기능을 개발하고 새 디렉터리에서는 긴급 수정 작업을 합니다.

```bash
cd ../my-project-fix
git status --short
git branch --show-current
```

현재 브랜치는 fix/login입니다. 실제 파일 수정과 테스트를 완료한 후 필요한 파일만 스테이징합니다. 아래 파일명은 가상의 프로젝트 예시입니다.

```bash
git add src/login.py
git diff --cached
git commit -m "Fix login validation"
```

원래 디렉터리의 feature/report는 그대로 유지됩니다.

## 3. 작업 종료 후 정리

커밋을 필요한 곳에 병합하거나 보존한 다음 worktree를 제거합니다. 먼저 작업 디렉터리에서 나옵니다.

```bash
cd ../my-project
git -C ../my-project-fix status --short
git worktree remove ../my-project-fix
git worktree list
```

git worktree remove는 일반적으로 수정·미추적 파일이 있는 작업 디렉터리의 제거를 거절합니다. 미완료 코드를 확인하고 보존한 뒤 제거합니다. worktree 제거는 브랜치 삭제와 별개입니다.

## 4. 실제 개발 환경의 주의점

Git은 일반적으로 동일 브랜치를 두 worktree에서 동시에 체크아웃하지 못하도록 막습니다. 별도 브랜치를 사용하거나 읽기·비교용 detached HEAD를 이용합니다.

```bash
git worktree add --detach ../my-project-review HEAD
```

개발 서버 포트, 로컬 DB, 환경 변수는 자동 분리되지 않습니다. 두 서버를 동시에 실행할 때 서로 다른 포트와 테스트 데이터 저장소를 사용하고 의존성 설치 및 빌드를 각각 진행합니다.

AI 코딩 도구도 독립적인 기능을 별도 worktree에서 진행하고, 변경된 파일을 검토한 뒤 병합하면 서로의 작업을 덮어쓰는 상황을 줄일 수 있습니다. 다만 같은 기능을 변경한다면 병합 충돌은 여전히 발생할 수 있습니다.

## 핵심 정리

작업을 임시 저장하고 브랜치를 반복 전환하지 않아도 여러 개발 환경을 운영할 수 있습니다. 각각의 작업을 명확하게 분리하고 실행 환경과 미커밋 변경을 관리하는 것이 중요합니다.

- [Git 공식 문서: git worktree](https://git-scm.com/docs/git-worktree)
- [GitHub Desktop 사용 방법](/git/github-desktop/)
- [AI 코딩 결과 검증 방법](/ai/ai-coding-git-diff-test/)

![커밋과 브랜치 참조는 공유하지만 체크아웃과 인덱스는 독립적이다.](/assets/images/editorial/git-git-worktree-parallel-development-deep-dive.svg)

*커밋과 브랜치 참조는 공유하지만 체크아웃과 인덱스는 독립적이다.*

## 5. 폐기 가능한 테스트 저장소에서 작업 분리 확인

다음 스크립트는 실서비스 저장소가 아닌 임시 디렉터리에서 worktree의 핵심 특성을 검증한다. Git 2.28 이상과 POSIX 셸을 가정한다.

~~~bash
root=$(mktemp -d)
git init -q -b main "$root/repo"
git -C "$root/repo" config user.name "Demo"
git -C "$root/repo" config user.email "demo@example.invalid"
echo base > "$root/repo/a.txt"
git -C "$root/repo" add a.txt
git -C "$root/repo" commit -qm "base"
git -C "$root/repo" switch -qc feature
echo feature > "$root/repo/a.txt"
git -C "$root/repo" worktree add -qb fix "$root/fix" main
test "$(cat "$root/repo/a.txt")" = feature
test "$(cat "$root/fix/a.txt")" = base
git -C "$root/repo" worktree remove "$root/fix"
git -C "$root/repo" worktree list
~~~

여기선 feature의 미커밋 변경이 남아 있어도 fix 디렉터리는 main의 base 데이터를 확인한다. 테스트 디렉터리를 삭제하기 전에 git status로 내용을 확인한다. worktree를 직접 파일 관리자에서 옮기면 등록 경로가 달라질 수 있으므로 git worktree move를 사용하거나 공식 repair 절차를 따른다. 등록 정보를 git worktree prune으로 정리할 때 이동된 작업물이 없어진 것인지 먼저 확인한다.

같은 작업 공간을 자동화 도구 여러 개가 사용한다면 worktree별 빌드 출력·캐시·포트·환경 구성도 분리한다. 데이터베이스 마이그레이션을 동일 운영 DB에 동시에 수행하는 것은 git 수준의 작업 분리로 해결되지 않는다.
