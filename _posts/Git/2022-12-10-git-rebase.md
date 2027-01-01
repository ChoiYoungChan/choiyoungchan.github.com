---
title:  "[Git] Git 특정 커밋 수정&삭제 하기"
excerpt: git rebase에 관하여

categories:
  - Git
tags:
  - [Github, Git, git rebase, 깃, 특정 커밋 수정&삭제]

toc: true
toc_sticky: true
 
date: 2023-01-10
last_modified_at: 2027-01-01
---

## Git rebase란?

rebase는 커밋에서 발생한 변경을 새로운 기준 커밋 위에 다시 적용해 새로운 커밋을 만드는 명령입니다. 내용이 같아도 부모·메타데이터가 달라져 커밋 해시가 바뀔 수 있습니다. 아직 공유하지 않은 작업을 정리하거나 feature 브랜치를 main 최신 상태 위로 옮길 때 유용합니다.

![기존 작업 커밋이 최신 main 위에 새 커밋으로 재배치되는 모습](/assets/images/editorial/git-rebase.svg)

## 실습: 기능 브랜치를 최신 main 위로 옮기기

깨끗한 작업 디렉터리에서 개인 기능 브랜치를 대상으로 실행합니다.

```bash
git switch feature
git status
git fetch origin
git rebase origin/main
git log --oneline --graph --all
```

충돌이 발생하면 Git이 표시한 파일을 해결하고 `git add <file>` 후 `git rebase --continue`를 실행합니다. 작업을 중단하고 시작 전 상태로 되돌리려면 `git rebase --abort`를 실행합니다. --skip은 현재 적용 중인 커밋을 건너뛰므로 해당 변경이 정말 불필요한지 먼저 확인합니다.

## 특정 커밋의 메시지 변경 및 합치기

```bash
git rebase -i HEAD~3
```

에디터에 마지막 3개의 커밋이 표시됩니다. pick은 유지, reword는 메시지 변경, edit는 내용 수정, squash는 직전 커밋과 합치기, drop은 커밋 제외입니다. 예를 들어 기능 구현 후 오타 수정과 포맷 수정이 따로 발생했다면 테스트가 통과한 상태에서 관련 변경을 하나로 합칠 수 있습니다.

## 공유 브랜치에서 주의할 점

이미 다른 개발자가 기반으로 삼은 공개 커밋을 임의로 다시 쓰면 이들의 브랜치와 충돌할 수 있습니다. 개인 원격 브랜치에서 의도적으로 재작성하는 경우에도 일반 --force 대신 `git push --force-with-lease`를 고려합니다. 이 옵션 또한 협업자의 안전을 자동으로 보장하는 것은 아니므로 새 원격 커밋과 브랜치 소유권을 확인해야 합니다.

작업 전 `git branch backup-before-rebase`로 백업 브랜치를 만들면 복구하기 쉽습니다. 공개 이력을 유지하면서 잘못된 변경을 취소하려면 git revert가 더 적합합니다. 완료 후 반드시 diff와 테스트로 결과를 검증하고, 원치 않은 파일이 사라지지 않았는지 확인합니다.

참고: [Git rebase 공식 매뉴얼](https://git-scm.com/docs/git-rebase).

[Top](#){: .btn .btn--primary }{: .align-right}
