---
title:  "[GIT] 깃 허브 브랜치(Branch)에 대하여(예시 Git 명령어 포함)"
excerpt: Git branches, HEAD, merge and collaboration

categories:
  - Git
tags:
  - [Branch, Git, 깃, 브랜치]

toc: true
toc_sticky: true
 
date: 2022-01-05
last_modified_at: 2027-01-02 02:45:00 +0900
---


## 개요
---
Git에서 브랜치는 commit을 가리키는 가벼운 참조입니다. 현재 커밋부터 다른 방향으로 작업할 수 있고, 별도 worktree를 만들지 않는 한 동일한 작업 디렉터리를 사용합니다.<br>
일반적으로 여러가지 버전의 브랜치를 만들어 보고 이를 합치는 식으로 작업하는데, 
이렇게 분기를 만드는 브랜치 생성을 통해 동일한 소스코드를 기반으로 서로 다른 버전을 만들거나, 서로 다른 작업을 할 수 있다.
<br>

### 사용 용도 & 전략
---
* 다른 방식의 코드로 테스트해보기 위해 테스트 버전을 만들 branch를 만듭니다.
* 백업 해두기 위해 branch를 만든다.
* **협업시 각각의 Collaborator 마다 본인만의 branch를 따로 만들어서 각자 작업을 완료한 후 이를 master branch에 merge 하여 병합하는 식의 작업을 합니다.** 
   팀원들 각각 독립적이고 서로 영향을 주지 않는 원격 브랜치를 만들어서 본인들이 맡은 부분의 코드를 짜고 master 브랜치에 합치는 식입니다.

어떻게 브랜치를 관리할 것인지에 대한 브랜치 전략은 회사마다 다르지만 이렇게 하는 것이 대부분 일반적 입니다.

* 팀원은 최신 main을 가져와 작업 브랜치를 만들고, 변경을 push한 뒤 팀의 리뷰 및 CI 절차에 따라 Pull Request로 main에 병합할 수 있습니다. 보호 브랜치에서는 직접 push할 수 없도록 설정하는 경우도 있습니다.<br>
   -> 즉, 통합(pull)하여 push하는 용도로 사용합니다.

* 원격 저장소에 있는 단 하나의 master 브랜치 -> 완성해나가는 중인 단 하나의 최종본이라고 생각하면 됩니다. 팀원들은 각자 작업한 것들을 이 master 브랜치에 merge 시켜 나가야 합니다.
<br>

### 관련 용어
---

```
Head
```
Head는 현재 작업 중인 branch를 가리키는 포인터입니다.

```
master
```
과거에 흔히 사용된 기본 브랜치 이름입니다. 현재 GitHub의 일반적인 기본값은 main이며 Git의 init.defaultBranch 설정으로 변경할 수 있습니다.
첫 commit 이후 초기 브랜치가 생성되며 이름은 설정에 따라 달라집니다.
보통 팀원들이 각자의 작업 코드를 하나로 합칠 때 사용하는 뼈대 브랜치로 사용할 수 있습니다.
최종 완성된 배포용 브랜치로 사용할 수도 있습니다.

<br>

### 명령어
---

```
git branch <branch_name>
# 새로운 브랜치를 생성합니다. <branch_name>은 생성할 브랜치의 이름입니다.

git branch -d <branch_name>
# 특정 브랜치를 삭제합니다. <branch_name>은 삭제할 브랜치의 이름입니다.

git branch -m <old_branch_name> <new_branch_name>
# 브랜치의 이름을 변경합니다.

git branch
# 로컬 브랜치 목록을 확인합니다. 현재 브랜치는 * 표시로 나타납니다.

git branch -a
# 로컬 브랜치와 원격 브랜치 목록을 모두 확인합니다.
```

```
git checkout <branch_name>
# 특정 브랜치로 이동합니다. <branch_name>은 이동할 브랜치의 이름입니다.

git checkout -b <branch_name>
#  새로운 브랜치를 생성하고 해당 브랜치로 이동합니다. <branch_name>은 생성할 브랜치의 이름입니다.

git checkout -
# 바로 전에 작업하던 브랜치로 이동합니다.
```

### 명령어 사용 예시
---

```
git checkout -b feature/new-feature
#  새로운 기능을 개발할 때, feature 브랜치를 생성하여 작업을 진행합니다.

git checkout -b bugfix/issue-123
#  버그를 수정할 때, bugfix 브랜치를 생성하여 작업을 진행합니다.

git checkout main
git merge feature/new-feature
#  개발이 완료된 기능이나 버그 수정 내용을 main 브랜치에 병합합니다
```

![Git 브랜치 병합 — base — main / feature — merge commit](/assets/images/editorial/git-branch-deep-dive.svg)

*Git 브랜치 병합 개념도 (설명용).* 

## 4. 브랜치와 작업 트리의 차이

브랜치는 전체 작업 디렉터리를 복사하는 것이 아니라 특정 commit을 가리키는 이름이다. 일반적인 checkout/switch는 동일한 worktree를 해당 커밋 내용으로 갱신한다. 현재 브랜치가 feature이면 HEAD는 refs/heads/feature를 가리키고 commit할 때 그 참조만 전진한다. detached HEAD에서는 브랜치 대신 특정 커밋을 직접 가리킨다.

### 새 임시 저장소에서 병합 재현

~~~bash
mkdir branch-demo && cd branch-demo
git init -b main
git config user.name Demo
git config user.email demo@example.invalid
printf 'base\n' > story.txt
git add story.txt
git commit -m base
git switch -c feature
printf 'feature\n' >> story.txt
git commit -am feature
git switch main
printf 'main\n' > other.txt
git add other.txt
git commit -m main
git merge --no-ff feature
git log --oneline --graph --all
git branch -d feature
~~~

두 경로에서 서로 다른 파일을 수정했기 때문에 병합할 수 있으며 merge commit에는 부모가 두 개 있다. fast-forward 가능할 때는 일반 merge가 별도 merge commit 없이 브랜치 포인터만 이동할 수 있다. 같은 줄을 수정하면 충돌할 수 있으므로 git status에서 충돌 파일을 열어 원하는 내용을 선택하고 git add 후 git commit한다. 중단하려면 git merge --abort를 사용한다.

## 5. 협업에서 유용한 명령

- git fetch origin: 원격 추적 브랜치 정보를 갱신하되 현재 브랜치에는 합치지 않는다.
- git switch -c feature/issue-123: 새 브랜치 생성 후 전환한다.
- git push -u origin feature/issue-123: 원격 브랜치를 등록하고 upstream 설정.
- git branch -d: 병합되지 않은 커밋이 있는 경우 일반적으로 삭제를 거절한다. 강제 삭제는 필요할 때 복구 가능성을 먼저 확인한다.
- 동시에 두 브랜치에서 작업할 필요가 있다면 git worktree를 사용한다.

[Git book: 브랜치](https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell)

<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
