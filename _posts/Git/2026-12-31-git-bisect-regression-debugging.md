---
title: "[Git] git bisect 사용법: 언제부터 오류가 발생했는지 찾는 회귀 버그 분석"
excerpt: "정상 커밋과 오류 커밋 사이를 이진 탐색하는 git bisect와 자동 테스트를 연결해 회귀 버그의 최초 발생 커밋을 찾는 방법입니다."
categories:
  - Git
tags:
  - Git
  - git bisect
  - Debugging
  - Regression Test
  - 버그 분석
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /git/git-bisect-regression-debugging/
---

## 수십 개 커밋 중 오류의 원인을 어떻게 찾을까?

프로그램은 어제까지 정상적으로 실행됐지만 최근 배포본에서는 오류가 발생한다고 가정해 봅시다. 로그를 살펴보면 발생 조건은 확인되지만 과거 커밋이 많아서 어떤 변경에서 문제가 처음 나타났는지 모르겠습니다. 모든 커밋을 순서대로 실행해 볼 필요는 없습니다.

**git bisect는 정상이라고 확인한 커밋과 오류가 발생하는 커밋 사이를 나누어 조사합니다.** 검사 결과가 정상이라면 그보다 나중에 발생한 변경을, 비정상이라면 그보다 이전에 발생한 변경을 조사하는 방식입니다. 선형이고 정상 상태에서 비정상 상태로 한 번 바뀌는 100개 후보의 경우 대략 7번 정도의 판별로 범위를 좁힐 수 있습니다. 병합이나 여러 번의 상태 변화가 있으면 결과 해석에 추가 확인이 필요합니다.

## 1. 실습용 Git 저장소 준비하기

아래 명령은 별도의 빈 디렉터리에 실습용 저장소를 만듭니다. Bash 환경과 Python 3가 필요하며 자신의 작업 중인 저장소가 아닌 곳에서 실행합니다.

```bash
mkdir bisect-demo
cd bisect-demo
git init -b main
git config user.name "Demo"
git config user.email "demo@example.com"

printf 'print(2 + 2)\n' > app.py
git add app.py
git commit -m "Good: return 4"
git tag good-demo

printf '# initial example\n' > README.md
git add README.md
git commit -m "Add documentation"

printf 'print(2 + 3)\n' > app.py
git add app.py
git commit -m "Bug: incorrect calculation"

printf '# another change\n' >> README.md
git add README.md
git commit -m "Update documentation"
```

첫 번째 커밋의 `app.py`는 4를 출력합니다. 세 번째 커밋부터 5를 출력하는 오류가 발생하지만, 네 번째 커밋은 문서를 수정했을 뿐입니다. 가장 최신에 수정한 커밋이 원인이라고 단정할 수 없는 이유입니다.

## 2. 정상 여부를 자동 판단하기

`git bisect start` 명령으로 탐색을 시작합니다. 현재 최신 커밋은 비정상, `good-demo` 태그는 정상입니다. Python 실행 파일 이름이 `python`인 환경에서는 아래 `python3`를 바꿔도 됩니다.

```bash
git bisect start HEAD good-demo
git bisect run sh -c 'out=$(python3 app.py) || exit 125; test "$out" = "4"'
```

`git bisect run`에 전달한 명령이 종료 코드 0을 반환하면 정상으로 판단합니다. 일반적인 비정상 종료 코드 1~127은 125를 제외하고 비정상으로 판단합니다. 종료 코드 125는 해당 커밋에서 테스트할 수 없음을 나타내는 별도의 예약 값입니다. 코드 자체가 실행되지 않는 경우에도 테스트가 잘못 판별할 수 있으므로 실무에서는 빌드와 테스트 명령의 종료 코드 계약을 먼저 확인해야 합니다. 여기서는 계산 결과만 판별하므로 인터프리터 실행 실패를 125로 분리합니다.

실행이 끝나면 Git은 `first bad commit`과 함께 `Bug: incorrect calculation` 커밋을 표시할 것입니다. 그 후 해당 커밋의 변경 내용과 당시의 맥락을 확인합니다.

```bash
git bisect log
git bisect reset
```

`git bisect reset`은 bisect 시작 전의 체크아웃 상태로 돌아갑니다. 최초 비정상 커밋의 해시를 기록하고 `git show <commit>`을 실행하면 당시 변경 사항을 확인할 수 있습니다.

## 3. 실제 프로젝트에서 주의할 점

- 검사를 시작하기 전 현재 작업 트리의 미완료 코드를 보존합니다. 별도 worktree에서 탐색하는 것도 방법입니다.
- 정상과 비정상을 판별하는 재현 테스트를 명확히 정합니다. 네트워크 상태나 현재 날짜에 따라 우연히 실패하는 테스트는 탐색 결과를 왜곡합니다.
- 과거 커밋이 의존성 변경 등으로 실행 불가능할 때는 이를 즉시 기능 오류로 판정하지 말고 `git bisect skip` 또는 자동 테스트 종료 코드 125로 구분합니다.
- 정상 상태로 복구했다가 다시 깨진 이력이 존재한다면 찾은 커밋을 원하는 오류의 재현 조건과 함께 검토해야 합니다.

## 핵심 정리

Git bisect는 문제의 최초 발생 지점을 좁히는 도구이지 수정 자체를 수행하는 도구는 아닙니다. 결과를 바탕으로 해당 커밋의 diff를 읽고, 실패를 재현하는 회귀 테스트를 추가한 뒤 수정하는 순서가 좋습니다. 어떤 커밋이 문제인지 근거 없이 추측하는 시간을 줄일 수 있습니다.


## 재현 테스트를 고정하고 탐색 결과를 증명하기

![재현 테스트를 고정하고 탐색 결과를 증명하기](/assets/images/editorial/git-git-bisect-regression-debugging-deep-dive.svg)

같은 회귀를 판별하도록 테스트를 구성하고, 근본 원인으로 알려진 커밋 해시와 bisect 결과를 대조하는 독립 실습입니다. 새 빈 임시 디렉터리에서 실행합니다.

~~~bash
git init -q -b main
git config user.name Demo
git config user.email demo@example.test
printf '4\n' > result.txt
git add result.txt && git commit -qm good
good=$(git rev-parse HEAD)
printf 'note\n' > other.txt
git add other.txt && git commit -qm note
printf '5\n' > result.txt
git commit -qam regression
bad=$(git rev-parse HEAD)
printf 'later\n' >> other.txt
git commit -qam later
git bisect start HEAD "$good"
git bisect run sh -c 'test -f result.txt || exit 125; test "$(cat result.txt)" = 4'
test "$(git rev-parse refs/bisect/bad)" = "$bad"
git bisect reset
test "$(git branch --show-current)" = main
~~~

refs/bisect/bad가 regression 커밋과 같고 reset 이후 main으로 돌아오는지 검사합니다. 실제 저장소에서는 탐색 스크립트를 작업 트리 밖에 놓아 checkout 과정에서 바뀌지 않게 합니다. 의존성 설치 실패와 기능 회귀를 구분하는 계약을 정의하고, flaky test는 같은 commit을 고정한 상태에서 반복 검증합니다. git bisect skip이 연속으로 발생하면 최초 bad가 유일하게 결정되지 않을 수 있습니다. merge DAG에서 결과는 항상 시간상 가장 오래된 커밋을 뜻하지 않으므로 git show와 부모 커밋에서도 같은 재현 조건을 확인합니다. git bisect log는 판별 이력 저장에, git bisect replay는 해당 이력 복원에 유용합니다.

### 참고 자료

- [Git 공식 문서: git bisect](https://git-scm.com/docs/git-bisect)
- [Git worktree 병렬 개발](/git/git-worktree-parallel-development/)

[Top](#){: .btn .btn--primary }{: .align-right}
