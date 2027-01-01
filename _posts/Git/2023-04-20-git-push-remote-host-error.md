---
title:  "[Git] git push WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED! 에러"
excerpt: fix git push WARNING REMOTE HOST IDENTIFICATION HAS CHANGED! error

categories:
  - Git
tags:
  - [Github, Git, git REMOTE HOST error, 깃, 원격 호스트 에러]

toc: true
toc_sticky: true
 
date: 2023-04-20
last_modified_at: 2027-01-02 02:45:00 +0900
---

## 경고의 의미

SSH는 서버 공개키를 known_hosts에 저장하여 이후 연결의 서버 신원을 검증한다. 서버가 새 키를 보내면 네트워크에 다른 서버가 있거나 서버 관리자가 키를 교체했을 수 있으므로 SSH가 연결을 중단한다. 2023년 3월 GitHub는 [RSA 키 교체를 공지했다](https://github.blog/2023-03-23-we-updated-our-rsa-ssh-host-key/). 이 문제는 그 사건을 계기로 작성한 글이며, 현재 발생한 경고에는 아래 절차를 적용한다.

~~~text
WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!
Host key verification failed.
fatal: Could not read from remote repository.
~~~

![SSH 호스트 확인 — 키 불일치 — 공식 지문 대조 — 일치한 키만 등록](/assets/images/editorial/git-push-remote-host-error-deep-dive.svg)

*SSH 호스트 확인 개념도 (설명용).* 

## 해결: 지문을 별도 신뢰 경로에서 대조한 뒤 갱신

2023년 GitHub RSA 키 교체는 실제 사건이지만, 같은 경고가 오늘 발생했다고 해서 같은 원인이라는 보장은 없다. 서버의 호스트 키는 자신의 개인 SSH 키와 다르다. 도메인을 가로채는 중간자 공격도 이 경고를 유발할 수 있다.

1. 먼저 git remote -v로 실제 접속 대상이 github.com인지 확인한다.
2. 공식 [GitHub SSH 키 지문](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)을 별도 HTTPS 접속으로 열어 새 지문과 대조한다. 회사 내부 서버라면 신뢰할 수 있는 관리자에게 새 키 지문을 확인한다.
3. 키 교체가 확인되면 known_hosts를 백업하고 해당 호스트 항목만 제거한다.
4. 다시 SSH에 접속했을 때 표시되는 키 종류 및 SHA256 지문이 공식 값과 정확히 같을 때만 수락한다.

~~~bash
git remote -v
ssh-keygen -F github.com
cp ~/.ssh/known_hosts ~/.ssh/known_hosts.backup
# 공식 지문으로 교체 사실을 확인한 후 실행
ssh-keygen -R github.com
ssh -T git@github.com
~~~

Windows PowerShell에서는 Copy-Item "$HOME/.ssh/known_hosts" "$HOME/.ssh/known_hosts.backup"으로 백업할 수 있다. ssh-keygen -R은 해당 호스트의 모든 등록 항목을 삭제할 수 있으므로 한 호스트에 키가 여러 종류 있는 환경은 필요한 키만 다시 등록한다. 별도 포트 2222를 사용했다면 [host]:2222 형태로 검색한다. GitHub가 쉘을 제공하지 않는다는 메시지를 출력하더라도 인증 성공일 수 있으며 ssh -T의 종료 코드만으로 성공을 판단하지 않는다.

## 5. 반복 발생 시 원인을 구분한다

| 현상 | 점검할 대상 |
| --- | --- |
| 공용 github.com의 키 변경 | 공식 공지와 키 지문 |
| 사내 서버 재설치 | 서버 관리자가 별도 경로로 제공한 지문 |
| 접속 네트워크에서만 변화 | DNS, 프록시, VPN, SSH 설정 |
| Permission denied (publickey) | 내 인증키 등록·권한, 호스트 키와 별개 |

### 현재 신뢰 기록의 변화 범위 확인

여러 서버를 이용하는 개발 PC에서는 known_hosts 전체 삭제가 다른 서버의 신뢰 기록까지 없앤다. 먼저 ssh-keygen -F로 검색하고, 새 지문 확인 후 해당 항목만 수정한다. 키 교체가 확정되지 않았다면 변경하지 말고 DNS/네트워크 및 공식 공지 확인을 우선한다. 키가 일치하는데 인증이 실패하면 ssh -vT git@github.com의 디버그 출력에서 인증 과정과 서버 신원 확인 과정을 구분한다. 디버그 로그를 다른 사람에게 게시할 때 경로와 계정 정보는 가린다.

ssh-keyscan은 서버가 제시하는 키를 수집하는 도구일 뿐 그 서버가 진짜임을 증명하지 않는다. StrictHostKeyChecking을 무조건 no로 바꾸거나 known_hosts를 /dev/null로 지정하면 검증 기능을 사실상 제거하므로 해결책으로 권장하지 않는다.

<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
