---
layout: single
lang: en
locale: en-US
title: "Find SHA-1 and SHA-256 signing certificate fingerprints in an APK or keystore"
excerpt: "Read certificate fingerprints with keytool or apksigner and distinguish upload keys from app-signing certificates."
description: "Read certificate fingerprints with keytool or apksigner and distinguish upload keys from app-signing certificates."
permalink: /en/unity/unity-fingerprint/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-12
last_modified_at: 2027-01-01
---

## Why certificate fingerprints matter

Some Android API integrations identify an application using its package name together with a signing certificate fingerprint. A fingerprint is a digest of the public certificate, not the private signing key or a password. The SHA-1 digest is 20 bytes; SHA-256 is 32 bytes. Copy the complete requested value.

## Read a keystore

Open a terminal where a compatible JDK's keytool is available. Navigate to the keystore file, then list the certificate information.

```bash
keytool -list -v -keystore my-upload-key.keystore
# Optional: specify one alias when the keystore has multiple entries
keytool -list -v -keystore my-upload-key.keystore -alias my-key-alias
```

Enter the password when prompted instead of including it in shell history. Look for Certificate fingerprints, SHA1 or SHA256 in the output. Example (truncated, not a real usable digest):

```text
Alias name: my-key-alias
Entry type: PrivateKeyEntry
Certificate fingerprints:
     SHA1: F5:A5:7E:6F:C2:CE:08:...
     SHA256: 93:A2:2C:38:3B:AF:...
```

Some JKS files display a warning about migrating to PKCS12. A format migration is unnecessary merely to read the fingerprints. Do not overwrite your only keystore or casually create a new signing identity.

## Read a signed APK

Android APK Signature Scheme v2/v3 signatures are not necessarily represented by legacy JAR entries. Prefer the Android SDK Build-Tools apksigner.

```bash
apksigner verify --print-certs app-release.apk
```

This reports signer certificate digests and whether verification succeeds. If Build-Tools is not on PATH, run its apksigner executable from the installed Android SDK location. For an APK containing a v1 JAR signature, keytool can also inspect that signature:

```bash
keytool -printcert -jarfile app-release.apk
```

The older combined -list -printcert invocation is not necessary. If an APK has only newer signatures, keytool may not report the expected certificate. Do not infer a signing fingerprint from the APK file hash alone.

## Select the correct digest

* Debug and release builds normally use different signing certificates.
* Under Play App Signing, the upload key and the app signing key may differ. Use the certificate of the APK that users actually install when configuring an API expecting the release signing certificate.
* Keep the package name, relevant SHA-1/SHA-256, and build/signing environment together. Verify the digest matches the registered integration and test on a signed build.

The original article showed abbreviated MD5, SHA1 and SHA256 output. Use the exact complete digest required by the service, and prefer SHA-256 where supported.
