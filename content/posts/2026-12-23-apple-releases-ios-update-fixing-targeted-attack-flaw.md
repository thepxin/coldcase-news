---
title: "Apple releases iOS 27.3.1, fixing a flaw that may have been exploited in a targeted attack"
date: "2026-12-23T14:43:59Z"
description: "Apple released iOS 27.3.1 and iPadOS 27.3.1 on December 21, 2026, addressing a backup flaw that may have been exploited against targeted individuals."
tags: ["Tech", "Software"]
desk: "tech"
case_id: "CC-0223"
verdict: ""
status: "report"
then: "Apple states that it is aware of a report that the flaw may have been exploited against specific targeted individuals on versions of iOS before iOS 27.3 ([Apple](https://support.apple.com/en-us/150281))."
now: "On December 21, 2026, Apple released iOS 27.3.1 and iPadOS 27.3.1, which address the issue ([Apple](https://support.apple.com/en-us/150281))."
verified: "2026-12-23"
toolkit: "general"
checked: "2026-12-23"
sourcing: "approved"
models: ["claude-haiku-5-5", "claude-sonnet-5-5"]
byline: "Rishit K."
origin: "editor"
edited: "editor"
products: ["iOS 27.3.1", "iPadOS 27.3.1"]
product_kind: "devices"

sources:
  - outlet: "Apple"
    tier: "A"
    kind: "official"
    date: "2026-12-21"
    title: "About the security content of iOS 27.3.1 and iPadOS 27.3.1"
    url: "https://support.apple.com/en-us/150281"
  - outlet: "Apple"
    tier: "A"
    kind: "official"
    date: "2026-12-21"
    title: "About the security content of macOS Golden Gate 27.3.1"
    url: "https://support.apple.com/en-us/150285"
social:
  hook: "Apple has released iOS 27.3.1 and iPadOS 27.3.1 to fix a flaw that may have been exploited in a targeted attack."
  x: "Apple has released iOS 27.3.1 and iPadOS 27.3.1 to fix a flaw that may have been exploited in a targeted attack.\n\nEvery line sourced: https://coldcasetech.com/posts/2026-12-23-apple-releases-ios-update-fixing-targeted-attack-flaw/\n\n#Apple #iOS"
  instagram: "Apple has released iOS 27.3.1 and iPadOS 27.3.1 to fix a flaw that may have been exploited in a targeted attack.\n\nFull story and every source: link in bio.\n\nColdCaseTech · An independent record of technology's promises\n\n#coldcasetech #apple #ios #software #technews #tech"
  tags: ["Apple", "iOS"]
  replies: ["Apple released iOS 27.3.1 and iPadOS 27.3.1 on December 21, 2026. The update addresses CVE-2026-145459 in MobileBackup.", "The flaw may have been exploited in an extremely sophisticated attack against specific targeted individuals on versions of iOS before iOS 27.3.", "Apple restricted the folders where SQLite databases are processed during backup. Which devices in your household are running the update?"]
  reel: ["Apple released iOS 27.3.1 and iPadOS 27.3.1 on December 21, 2026.", "Apple says a flaw may have been exploited in an extremely sophisticated attack.", "Apple credits the finding to Maddie Stone and Bill Marczak."]
cover:
  image: "https://images.unsplash.com/photo-1558494949-ef010cbdcc31?auto=format&fit=crop&w=1200&q=80"
  alt: "Apple releases iOS 27.3.1, fixing a flaw that may have been exploited in a targeted attack"
  relative: false
draft: false
---

Apple released iOS 27.3.1 and iPadOS 27.3.1 on December 21, 2026, addressing a flaw that may have been exploited in an attack against specific targeted individuals ([Apple](https://support.apple.com/en-us/150281)). The company states that it is aware of a report of such an attack, which it describes as "extremely sophisticated", on versions of iOS before iOS 27.3 ([Apple](https://support.apple.com/en-us/150281)).

The flaw, listed as CVE-2026-145459, is in a component named MobileBackup ([Apple](https://support.apple.com/en-us/150281)). Processing a maliciously crafted SQLite database may lead to arbitrary code execution, according to Apple ([Apple](https://support.apple.com/en-us/150281)). The company addressed the issue by restricting the folders where SQLite databases are processed during backup ([Apple](https://support.apple.com/en-us/150281)).

Apple credits the finding to Maddie Stone of OpenAI and Bill Marczak of The Citizen Lab at The University of Toronto's Munk School ([Apple](https://support.apple.com/en-us/150281)).

The same document lists two further issues ([Apple](https://support.apple.com/en-us/150281)). One, in a component named boringssl, may have allowed an attacker in a privileged network position to intercept network traffic ([Apple](https://support.apple.com/en-us/150281)). The other, in WebKit, may have allowed a website to determine a user's internet protocol address with Private Relay turned on ([Apple](https://support.apple.com/en-us/150281)).

## Key Facts

| Item | Detail | Source |
|---|---|---|
| Updates | iOS 27.3.1 and iPadOS 27.3.1 | [Apple](https://support.apple.com/en-us/150281) |
| Release date | December 21, 2026 | [Apple](https://support.apple.com/en-us/150281) |
| Flaw with a report of exploitation | CVE-2026-145459, in MobileBackup | [Apple](https://support.apple.com/en-us/150281) |
| Network traffic flaw | CVE-2026-114015, in boringssl | [Apple](https://support.apple.com/en-us/150281) |
| Private Relay flaw | CVE-2026-145443, in WebKit | [Apple](https://support.apple.com/en-us/150281) |

## Timeline

- **2026-12-21**: Apple released iOS 27.3.1 and iPadOS 27.3.1 ([Apple](https://support.apple.com/en-us/150281)).
- **2026-12-21**: Apple also released macOS Golden Gate 27.3.1 ([Apple](https://support.apple.com/en-us/150285)).

## Details (as Reported)

- The iPhone update is available for iPhone 11 and later ([Apple](https://support.apple.com/en-us/150281)).
- On the iPad, it covers iPad mini 6th generation and later, iPad 9th generation and later and iPad Air 4th generation and later ([Apple](https://support.apple.com/en-us/150281)).
- It also covers iPad Pro 11-inch 2nd generation and later and iPad Pro 12.9-inch 4th generation and later ([Apple](https://support.apple.com/en-us/150281)).
- Apple states that it does not disclose, discuss or confirm security issues until an investigation has occurred and patches or releases are available ([Apple](https://support.apple.com/en-us/150281)).

{{< recommend >}}


## What Is Not Yet Confirmed

Apple describes the exploitation as something it is aware of from a report, stating that the issue "may have been exploited" ([Apple](https://support.apple.com/en-us/150281)).

