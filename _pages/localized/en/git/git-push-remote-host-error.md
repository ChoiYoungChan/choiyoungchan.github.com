---
layout: single
lang: en
locale: en-US
title: "Fix Git SSH: REMOTE HOST IDENTIFICATION HAS CHANGED"
excerpt: "Diagnose a changed SSH host key, verify its fingerprint independently and restore Git access."
description: "Diagnose a changed SSH host key, verify its fingerprint independently and restore Git access."
permalink: /en/git/git-push-remote-host-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-04-20
last_modified_at: 2027-01-01
---

## Why Git refuses the connection
SSH stores a server's host key in ~/.ssh/known_hosts. Later connections compare the received key against the known key. If it differs, the client refuses authentication under strict checking. Host reinstallations, planned key rotations or a different server at an old address can cause this; interception or redirection is also possible.

GitHub's March 2023 RSA key rotation was a legitimate example: [GitHub's announcement](https://github.blog/2023-03-23-we-updated-our-rsa-ssh-host-key/).

Typical error:

~~~text
WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!
IT IS POSSIBLE THAT SOMEONE IS DOING SOMETHING NASTY!
Someone could be eavesdropping on you right now (man-in-the-middle attack)!
It is also possible that a host key has just been changed.
Host key verification failed.
fatal: Could not read from remote repository.
~~~

## Step 1. Verify the host and fingerprint
Inspect git remote -v and confirm the hostname, port and SSH configuration. Compare the fingerprint in the warning to the current provider's trusted documentation or get it through an independent authenticated administrator channel. For GitHub use its [SSH key fingerprint documentation](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints). Do not accept a key merely because a scan of the currently connected host shows the same fingerprint.

## Step 2. Remove only the verified stale entry
If the change is confirmed legitimate, remove the old recorded key for that hostname:

~~~bash
ssh-keygen -R github.com
~~~

For a custom SSH port use the exact bracketed host/port form shown by the client. This changes only the relevant known-host entry; it does not change your account's private key.

## Step 3. Reconnect and confirm
~~~bash
ssh -T git@github.com
~~~

Compare the newly displayed fingerprint to the independently verified value before accepting. A successful GitHub SSH test reports authenticated access but does not provide shell access. Then try git push on the intended branch.

## If the warning repeats
For rebuilt development VMs, verify the new key via the provisioner or console before replacing the specific old entry. Consider persistent server host keys or host certificates managed by the administrator. Do not globally turn off StrictHostKeyChecking or direct UserKnownHostsFile to /dev/null: that suppresses the very check protecting against impostor hosts. If the verified fingerprint and actual connection disagree, stop and investigate DNS, proxy configuration and network path.

## Distinguish server from user keys
A host identity warning is different from Permission denied (publickey), which generally concerns the client's authentication credential. Only reset the mechanism that failed.

