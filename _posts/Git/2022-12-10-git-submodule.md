---
title:  "[Git] Git에서 하위 디렉토리로 포함시키는 방법에 관하여"
excerpt: git submodule에 관하여

categories:
  - Git
tags:
  - [Github, Git, git submodule, 깃, 서브모듈]

toc: true
toc_sticky: true
 
date: 2022-01-10
last_modified_at: 2027-01-02
---

## 서브모듈이 기록하는 것은 무엇인가

상위 저장소는 하위 저장소 전체 내용을 일반 파일로 추적하지 않습니다. gitlink라는 항목에 특정 커밋을 기록하고 .gitmodules에는 경로와 URL을 저장합니다. 따라서 상위 프로젝트의 특정 커밋을 체크아웃하면 의존성의 정확한 버전도 재현할 수 있습니다.

![상위 저장소의 gitlink가 하위 커밋을 가리키는 구조](/assets/images/editorial/git-submodule.svg)

## 추가부터 협업까지

~~~bash
git submodule add https://example.com/team/lib.git vendor/lib
git add .gitmodules vendor/lib
git commit -m "Pin library version"
# 다른 개발자의 초기 작업
git clone --recurse-submodules <parent-repo-url>
# 이미 clone한 경우
git submodule update --init --recursive
~~~

example.com은 설명용 주소입니다. 실제 프로젝트 URL로 바꿉니다. 기본 update는 최신 브랜치가 아니라 상위 저장소가 기록한 커밋으로 이동합니다. 의도적으로 최신 원격 브랜치를 반영하려면 git submodule update --remote를 사용한 뒤 상위 저장소의 gitlink 변경을 검토·커밋합니다.

## 하위 저장소 수정 및 반영

~~~bash
cd vendor/lib
git switch -c fix/example
# 수정하고 테스트한 다음
git add .
git commit -m "Fix library"
git push -u origin fix/example
cd ../..
git add vendor/lib
git commit -m "Update pinned library revision"
~~~

하위 저장소의 커밋이 공유 원격에서 접근 가능한 상태인지 확인한 후 상위 커밋을 배포해야 합니다. 그렇지 않으면 협업자의 checkout이 실패합니다. detached HEAD에 직접 커밋하면 브랜치가 그 커밋을 가리키지 않을 수 있으므로 작업 브랜치를 먼저 만드세요.

## 제거와 CI

정말 의존성 제거를 결정했다면 git submodule deinit -f vendor/lib와 git rm vendor/lib를 사용하고 .gitmodules 및 잔여 경로를 검토합니다. 소중한 미커밋 작업은 먼저 보존하고 삭제 대상 경로를 정확히 확인하세요.

CI에서는 recursive clone, 접근 권한, pin한 커밋의 존재 여부를 확인합니다. 버전 업데이트를 자동으로 따라가게 하려는 패키지라면 패키지 매니저나 lockfile이 더 단순한 선택일 수 있습니다.

[Git 공식 문서: git-submodule](https://git-scm.com/docs/git-submodule)

[Top](#){: .btn .btn--primary }{: .align-right}
