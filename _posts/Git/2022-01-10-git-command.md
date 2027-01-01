---
title:  "[Git] 깃 명령어 Git Command 정리"
excerpt: Git 명령어 정리

categories:
  - Git
tags:
  - [Github, Git]

toc: true
toc_sticky: true
 
date: 2022-01-10
last_modified_at: 2027-01-02
---

## Git 실전 작업 흐름: 작업 트리, 인덱스, 커밋

![Git 실전 작업 흐름: 작업 트리, 인덱스, 커밋](/assets/images/editorial/git-git-command-deep-dive.svg)

Git 명령어를 외우기보다 세 저장 위치의 차이를 이해하면 실수를 줄일 수 있습니다. 작업 트리는 편집 중인 파일, 인덱스는 다음 커밋의 스냅샷, HEAD는 현재 커밋입니다. 원격 추적 브랜치는 마지막 fetch로 확인한 원격 상태이지 실시간 원격 상태가 아닙니다.

| 목표 | 명령 | 주의 |
| --- | --- | --- |
| 초기화 | git init | 새 저장소에서 실행 |
| 신원 설정 | git config user.name "Name" | --global 없이 해당 저장소만 설정 |
| 가져오기 | git fetch origin | 현재 브랜치 변경 없음 |
| 브랜치 | git switch -c feature | 작업 트리 충돌 시 중단 |
| 스테이징 | git add -p | 필요한 변경만 선택 |
| 비교 | git diff / git diff --cached | 작업 트리→인덱스 / 인덱스→HEAD |
| 커밋·공유 | git commit -m "fix"; git push -u origin feature | 이미 공유한 커밋 amend 주의 |
| 최신 반영 | git pull --ff-only | 분기 시 자동 병합 대신 중단 |
| 임시 보관 | git stash push -u | 추적되지 않은 파일도 포함; ignored 파일은 제외 |

빈 임시 디렉터리에서 다음 실습을 실행합니다.

~~~bash
git init -q -b main
git config user.name Example
git config user.email example@example.test
printf 'one\n' > file.txt
git add file.txt
git commit -qm base
printf 'two\n' >> file.txt
git add file.txt
printf 'three\n' >> file.txt
git diff --cached
git diff
git restore --staged file.txt
test "$(git diff --cached | wc -l)" -eq 0
git stash push -qm example
git stash pop -q
grep -q three file.txt
~~~

staged diff에는 two만, 일반 diff에는 three만 표시됩니다. restore --staged는 작업 파일을 지우지 않습니다. 반대로 git restore file.txt는 인덱스에서 작업 트리를 복원하므로 커밋되지 않은 수정이 사라질 수 있습니다.

merge는 두 이력을 연결하고 rebase는 선택한 커밋을 새 기반 위에 다시 만들어 해시를 바꿉니다. pull은 설정에 따라 merge 또는 rebase를 하므로 언제나 fetch+merge라고 단정할 수 없습니다. 공유 브랜치에 이미 push한 이력은 협업자와 조율 없이 재작성하지 마세요. git rm -f도 파일 변경을 잃을 수 있으니 먼저 diff를 확인합니다. [Git 공식 명령 문서](https://git-scm.com/docs).


## 브랜치와 변경 복구: 상황별 선택

| 상황 | 먼저 할 일 | 이후 명령 |
| --- | --- | --- |
| 원격 주소 확인 | git remote -v | git remote show origin |
| 저장소 복제 | 사용할 URL 확인 | git clone URL |
| 내 브랜치 확인 | git branch -a | git switch feature |
| 브랜치 이름 변경 | git branch -m new-name | 원격 브랜치는 별도 관리 |
| 병합 완료 브랜치 정리 | git branch --merged | git branch -d feature |
| 마지막 커밋 메시지 수정 | git status | git commit --amend -m "message" (공유 전) |
| 두 커밋 비교 | git log --oneline | git diff HEAD^ HEAD |
| 병합 충돌 | git status | 파일 수정 후 git add, git merge --continue |
| 리베이스 충돌 | git status | 파일 수정 후 git add, git rebase --continue |

복구가 목적이면 git reflog를 확인하여 이전 HEAD 해시를 찾고 git branch rescue HASH로 복구용 브랜치를 만드세요. reflog는 로컬 기록이고 만료될 수 있으며 한 번도 Git에 저장하지 않은 파일은 복구하지 못할 수 있습니다. 충돌 해결이 잘못되었으면 진행 중인 merge/rebase에 대해 각각 --abort를 사용해 시작 상태로 되돌리는 방법을 검토합니다. 이미 공유한 커밋의 논리적 취소는 git revert로 새 반대 변경 커밋을 생성하는 편이 협업에 적합합니다. 

## 원격 변경을 검토하고 합치기

~~~bash
git fetch origin
git log --oneline HEAD..origin/main
git diff HEAD..origin/main
git merge --ff-only origin/main
~~~

위 명령은 현재 브랜치에서 origin/main의 변경을 검토하고 fast-forward가 가능한 경우만 반영합니다. 현재 브랜치가 갈라졌다면 merge/rebase 정책부터 선택합니다. git add -f는 ignore 규칙에도 불구하고 추가하므로 비밀 키·빌드 산출물에는 주의합니다. git stash list로 임시 변경을 확인하고 불안하면 pop 대신 apply로 먼저 복원 결과를 점검하세요. git config --list --show-origin은 설정 출처까지 보여줍니다.

[Top](#){: .btn .btn--primary }{: .align-right}
