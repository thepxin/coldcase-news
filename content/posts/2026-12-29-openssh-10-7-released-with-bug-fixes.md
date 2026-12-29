---
title: "OpenSSH 10.7 is released with an unprecedented number of bug fixes, the project states"
date: "2026-12-29T11:48:45Z"
description: "OpenSSH 10.7, released on December 28, 2026, carries what the project calls an unprecedented number of bug fixes, some with security impact."
tags: ["Tech", "Software"]
desk: "tech"
case_id: "CC-0243"
verdict: ""
status: "report"
then: "OpenSSH 10.6 preceded the new version by 2.5 months, according to the project's release notes ([OpenSSH](https://www.openssh.org/releasenotes.html))."
now: "On December 28, 2026, the project released OpenSSH 10.7, with what it describes as an unprecedented number of bug fixes, including some with security impact ([OpenSSH](https://www.openssh.org/releasenotes.html))."
verified: "2026-12-29"
toolkit: "infra"
checked: "2026-12-29"
sourcing: "approved"
models: ["gemini-helium"]
byline: "Rishit K."
origin: "editor"
edited: "editor"
products: ["OpenSSH 10.7"]
product_kind: "devices"

sources:
  - outlet: "OpenSSH"
    tier: "A"
    kind: "official"
    date: "2000-03-05"
    title: "OpenSSH: Release Notes"
    url: "https://www.openssh.org/releasenotes.html"
social:
  hook: "The OpenSSH project released OpenSSH 10.7 on December 28, 2026. It describes the update as having an unprecedented number of bug fixes."
  x: "The OpenSSH project released OpenSSH 10.7 on December 28, 2026. It describes the update as having an unprecedented number of bug fixes.\n\nEvery line sourced: https://coldcasetech.com/posts/2026-12-29-openssh-10-7-released-with-bug-fixes/\n\n#OpenSSH #Software"
  instagram: "The OpenSSH project released OpenSSH 10.7 on December 28, 2026. It describes the update as having an unprecedented number of bug fixes.\n\nFull story and every source: link in bio.\n\nColdCaseTech · An independent record of technology's promises\n\n#coldcasetech #openssh #software #technews #tech"
  tags: ["OpenSSH"]
  replies: ["According to the official OpenSSH release notes, version 10.7 was released on December 28, 2026, with more changes in 2.5 months than in the whole of 2025.", "The OpenSSH team states that it will make more frequent releases for now, and a future release will begin the process of removing support for compression.", "OpenSSH reports cases where a security bug found by artificial intelligence tools was later discovered by another researcher. Will you update more frequently?"]
  reel: ["OpenSSH states that version 10.7 has an unprecedented number of bug fixes.", "OpenSSH 10.7 was released on December 28, 2026, with more frequent releases for now.", "More changes were committed in 2.5 months than in the whole of 2025."]
cover:
  image: "https://images.unsplash.com/photo-1558494949-ef010cbdcc31?auto=format&fit=crop&w=1200&q=80"
  alt: "OpenSSH 10.7 is released with an unprecedented number of bug fixes, the project states"
  relative: false
draft: false
---

The OpenSSH project released version 10.7 on December 28, 2026, with what it describes as an unprecedented number of bug fixes, including some with security impact ([OpenSSH](https://www.openssh.org/releasenotes.html)). More changes were committed in the 2.5 months between versions 10.6 and 10.7 than in the whole of 2025, the project states ([OpenSSH](https://www.openssh.org/releasenotes.html)).

One fix closes a memory flaw on the client side that the notes describe as remotely exploitable ([OpenSSH](https://www.openssh.org/releasenotes.html)). It arises when a connection is made to a trusted but hostile server, and only in a mode of session sharing that is not the default ([OpenSSH](https://www.openssh.org/releasenotes.html)).

The project sets three security issues apart from the others in its list ([OpenSSH](https://www.openssh.org/releasenotes.html)). The remaining ones have limited impact, are difficult to reach in practice or affect very rare combinations of configuration and circumstance, according to the notes ([OpenSSH](https://www.openssh.org/releasenotes.html)).

The release is also the project's initial response to growing uncertainty about classical cryptography ([OpenSSH](https://www.openssh.org/releasenotes.html)). Its stated aim is to ease the move to post-quantum cryptography as quickly as possible ([OpenSSH](https://www.openssh.org/releasenotes.html)).

## Key Facts

| Item | Detail | Source |
|---|---|---|
| Version | OpenSSH 10.7 | [OpenSSH](https://www.openssh.org/releasenotes.html) |
| Release date | December 28, 2026 | [OpenSSH](https://www.openssh.org/releasenotes.html) |
| Previous version | OpenSSH 10.6 | [OpenSSH](https://www.openssh.org/releasenotes.html) |
| Planned for the next release | Finite field Diffie-Hellman key agreement disabled by default in the client | [OpenSSH](https://www.openssh.org/releasenotes.html) |
| Release schedule | More frequent releases for now | [OpenSSH](https://www.openssh.org/releasenotes.html) |

## Timeline

- **2026-12-28**: The project released OpenSSH 10.7 ([OpenSSH](https://www.openssh.org/releasenotes.html)).

## Details (as Reported)

- The project attributes the volume of fixes to reports from a large number of community members and to a scanner for open source software run by Anthropic ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- A second fix concerns Kerberos sign-ins, where an attacker placed between a server and its key distribution centre could attempt to substitute a ticket ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- That attacker would also need valid login credentials for the server, the notes state ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- The third concerns an optional library named LDNS, whose use has been downgraded to experimental ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- In the server, the next release will disable by default elliptic curve Diffie-Hellman for prime fields smaller than 384 bits, the project states ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- The project states that a future release will begin the process of removing support for compression ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- It reports cases in which a security bug identified by artificial intelligence tools was later discovered independently by a different researcher ([OpenSSH](https://www.openssh.org/releasenotes.html)).

{{< recommend >}}


## What Is Not Yet Confirmed

The sources do not list open questions.

